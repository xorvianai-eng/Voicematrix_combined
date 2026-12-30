"""Validate programme requirements against the Phase 2 approved asset registry."""

from .constants import NAKSHATRAS


class AssetValidationService:
    def __init__(self, db):
        self.db = db

    async def validate(self, tenant_id: str, programme: dict, qualifying_planets: list[str]) -> dict:
        requirements = []
        for planet in qualifying_planets:
            for category in programme["required_planet_categories"]:
                requirements.append({
                    "requirement_key": f"planet:{planet}:{category}:{programme['code']}",
                    "category": category, "programme": programme["code"], "planet": planet,
                    "description": f"{category.replace('_', ' ')} for {planet.title()} in {programme['name']}",
                })
        for session in range(1, programme["core_sessions"] + 1):
            requirements.append({
                "requirement_key": f"core:{programme['code']}:{session}",
                "category": "core_session", "programme": programme["code"], "session_number": session,
                "description": f"{programme['name']} core session {session}",
            })
        if programme.get("requires_nakshatra_collection"):
            for nakshatra in NAKSHATRAS:
                requirements.append({
                    "requirement_key": f"nakshatra:{nakshatra}:{programme['code']}",
                    "category": "nakshatra_deity", "programme": programme["code"], "nakshatra": nakshatra,
                    "description": f"{programme['name']} Nakshatra deity mantra: {nakshatra.replace('_', ' ').title()}",
                })

        records = []
        issues = []
        matched = []
        for requirement in requirements:
            result = await self._resolve(tenant_id, requirement)
            records.extend(result["records"])
            issues.extend(result["issues"])
            matched.extend(result["matched"])
        unique_matched = {item["asset_id"]: item for item in matched}
        missing = [
            {k: v for k, v in record.items() if k in {
                "requirement_key", "description", "category", "programme", "planet",
                "nakshatra", "session_number", "status",
            }} for record in records if record["status"] != "matched"
        ]
        return {
            "status": "complete" if requirements and not issues else "incomplete",
            "requirement_count": len(requirements), "matched_count": len(unique_matched),
            "matched_assets": list(unique_matched.values()), "missing_mappings": missing,
            "issues": issues, "records": records,
        }

    async def _resolve(self, tenant_id: str, requirement: dict) -> dict:
        query = {
            "tenant_id": tenant_id, "approval_status": "approved",
            "category": requirement["category"], "programme": requirement["programme"],
        }
        for key in ("planet", "nakshatra", "session_number"):
            if requirement.get(key) is not None:
                query[key] = requirement[key]
        mappings = await self.db.audio_asset_mappings.find(query).to_list(100)
        if not mappings:
            return self._failure(requirement, "missing_mapping", "No approved registry mapping exists.")

        valid = []
        records = []
        issues = []
        for mapping in mappings:
            asset = await self.db.audio_assets.find_one({
                "tenant_id": tenant_id, "asset_id": mapping["asset_id"],
            })
            if not asset:
                issues.append(self._issue(requirement, "missing_asset", "Mapped asset no longer exists.", mapping["asset_id"]))
                continue
            state = None
            if asset.get("is_duplicate"):
                state = ("duplicate_asset", "The mapped asset is marked as a duplicate.")
            elif asset.get("verification_status") != "verified":
                state = ("unverified_asset", "The mapped asset is not verified.")
            elif not asset.get("active"):
                state = ("inactive_asset", "The mapped asset is inactive.")
            elif asset.get("audio_validation_status") != "valid":
                state = ("audio_not_validated", "The mapped asset has no decoded-audio validation.")
            elif asset.get("storage_provider") != "r2" or asset.get("storage_status") != "verified" or not asset.get("storage_object_key") or not asset.get("sha256_checksum"):
                state = ("storage_unverified", "The mapped asset has no verified private R2 object and SHA-256 checksum.")
            if state:
                issues.append(self._issue(requirement, state[0], state[1], asset["asset_id"]))
                continue
            snapshot = {
                "asset_id": asset["asset_id"], "filename": asset["filename"],
                "version": asset.get("version", 1), "mapping_id": mapping["mapping_id"],
                "category": mapping["category"], "programme": mapping.get("programme"),
                "planet": mapping.get("planet"), "nakshatra": mapping.get("nakshatra"),
                "session_number": mapping.get("session_number"),
            }
            valid.append(snapshot)
        unique = {item["asset_id"]: item for item in valid}
        valid = list(unique.values())
        if requirement["category"] == "core_session" and len(valid) > 1:
            return self._failure(requirement, "ambiguous_mapping", "Multiple active verified assets are mapped to this core session.")
        if not valid:
            # Preserve specific registry failures rather than collapsing them into a generic missing item.
            for issue in issues:
                records.append(self._record(requirement, issue["status"], issue.get("asset_id"), issue["message"]))
            return {"records": records, "issues": issues, "matched": []}
        for asset in valid:
            records.append(self._record(requirement, "matched", asset["asset_id"], "Approved and available.", asset))
        return {"records": records, "issues": [], "matched": valid}

    def _failure(self, requirement: dict, status: str, message: str) -> dict:
        issue = self._issue(requirement, status, message)
        return {"records": [self._record(requirement, status, None, message)],
                "issues": [issue], "matched": []}

    @staticmethod
    def _issue(requirement: dict, status: str, message: str, asset_id: str | None = None) -> dict:
        return {"requirement_key": requirement["requirement_key"], "status": status,
                "asset_id": asset_id, "message": message}

    @staticmethod
    def _record(requirement: dict, status: str, asset_id: str | None,
                message: str, asset: dict | None = None) -> dict:
        return {**requirement, "status": status, "asset_id": asset_id,
                "message": message, "asset": asset}
