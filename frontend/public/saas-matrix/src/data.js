window.VM_DATA = {
  meta: {
    portfolioYear: "2026",
    heroEyebrow: "VOICEMATRIX · AI SOFTWARE PORTFOLIO 2026",
    heroTitle: "Intelligence for Every Next Move.",
    heroKicker: "One Ecosystem. Thirty Products.",
    heroDescription: "Explore a growing ecosystem of AI-powered software designed to create, publish, market, automate and transform the way businesses operate. From AI-powered publishing and media production to marketing automation, clinical intelligence and business productivity, VoiceMatrix brings specialised software together in one connected ecosystem."
  },
  categories: [
    { id: "growth", brand: "VoiceMatrix Growth", short: "Growth", title: "Marketing, SEO & Growth Intelligence", description: "Advertising, search visibility, competitor research, distribution and audience engagement." },
    { id: "creative", brand: "VoiceMatrix Creative", short: "Creative", title: "AI Content Creation & Creative Production", description: "Visual, video, presentation and user-generated content production, supported by AI." },
    { id: "media", brand: "VoiceMatrix Media", short: "Media", title: "Publishing, Books & Podcast Ecosystem", description: "A connected creative territory spanning manuscripts, audiobooks, podcasts and distribution." },
    { id: "intelligence", brand: "VoiceMatrix Intelligence", short: "Intelligence", title: "Voice, Audio & Conversational AI", description: "Audio intelligence, real-time avatars and personalised voice and frequency experiences." },
    { id: "health", brand: "VoiceMatrix Health", short: "Health", title: "Health, Wellness & Medical AI", description: "Personalised wellness experiences and retinal biomarker intelligence." },
    { id: "wisdom", brand: "VoiceMatrix Wisdom", short: "Wisdom", title: "Astrology & Traditional Intelligence", description: "Jyotish, Prashna and Nadi interpretation through dedicated product experiences." },
    { id: "platforms", brand: "VoiceMatrix Platforms", short: "Platforms", title: "Education, Business Platforms & Administration", description: "Learning, commerce content workflows and centralised portfolio administration." }
  ],
  // Approved first commercial launch collection (10 products). Biblion launches first.
  firstLaunch: ["biblion", "omnipublish", "nadi-intelligence", "linkforgeai", "audimetrix", "adcraft", "omnireachai", "merchion", "matrixlive", "jyotir"],
  products: [
    { id:"adcraft", name:"AdCraft AI", category:"growth", status:"launch", description:"The acquisition engine of the VoiceMatrix ecosystem. Designed to support marketing campaigns, advertising workflows and customer acquisition." },
    { id:"ai-seo", name:"AI SEO", alias:"AI_SEO", category:"growth", status:"soon", description:"SEO research, keyword intelligence, website optimisation and search visibility." },
    { id:"ad-intelligence", name:"Ad Intelligence", alias:"Ad_Intelligence", category:"growth", status:"soon", description:"Competitor advertising research, ad analysis and campaign intelligence." },
    { id:"publivio", name:"Publivio", alias:"Article Submitter", category:"growth", status:"soon", description:"Article submission, publishing, syndication and distribution." },
    { id:"linkforgeai", name:"LinkForgeAI", category:"growth", status:"launch", description:"An AI-powered SEO and link-building platform for digital visibility and organic growth." },
    { id:"virion", name:"VIRION", category:"growth", status:"soon", description:"Your AI business growth team." },
    { id:"omnireachai", name:"OmniReach", category:"growth", status:"launch", description:"The engagement and communications engine of the VoiceMatrix ecosystem. Designed for omnichannel messaging and customer communication workflows." },

    { id:"xorcanva", name:"Xorcanva", category:"creative", status:"soon", description:"AI graphic design and visual creative generation." },
    { id:"videoforge", name:"VideoForge", category:"creative", status:"soon", description:"AI video generation, editing and repurposing workflows." },
    { id:"humanly-ai", name:"Humanly AI", category:"creative", status:"soon", description:"AI-assisted writing, humanisation and language refinement." },
    { id:"present-iq", name:"Present IQ", category:"creative", status:"soon", description:"AI presentation creation, structure, narrative and slide generation." },
    { id:"ugc-ads-creator", name:"UGC ADS Creator", category:"creative", status:"soon", description:"AI user-generated content creation for advertising and social campaigns." },

    { id:"biblion", name:"Biblion", category:"media", status:"launch", featured:true, description:"An AI-powered book creation platform that helps transform ideas, knowledge and expertise into professionally structured books." },
    { id:"omnipublish", name:"OmniPublish", category:"media", status:"launch", description:"A book-to-media publishing ecosystem designed to transform written knowledge into engaging multimedia content and distribute it across channels." },
    { id:"audiobook-creator", name:"AudioBook Creator", category:"media", status:"soon", description:"AI audiobook production, narration, mastering and distribution preparation." },
    { id:"audio-podcast-creator", name:"Audio Podcast Creator", category:"media", status:"soon", description:"AI podcast recording, editing, enhancement and publishing workflows." },
    { id:"video-podcast-creator", name:"Video Podcast Creator", category:"media", status:"soon", description:"AI video podcast production, clips, captions and repurposing." },
    { id:"podforgeai", name:"PodForgeAI", category:"media", status:"soon", description:"End-to-end podcast planning, production, distribution and growth tooling." },

    { id:"audimetrix", name:"AudiMetrix", category:"intelligence", status:"launch", description:"AI-powered audio analysis and audio intelligence." },
    { id:"matrixlive", name:"MatrixLive", category:"intelligence", status:"launch", description:"An AI-powered real-time avatar and voice interaction platform." },
    { id:"voicematrix", name:"VoiceMatrix", category:"intelligence", status:"soon", description:"Core voice AI, conversational interface and multilingual voice experiences." },

    { id:"meditation-os", name:"Meditation OS", category:"health", status:"soon", description:"Personalised, voice-guided meditation and wellness experiences." },
    { id:"retinaiq", name:"RetinaIQ", category:"health", status:"soon", description:"AI retinal biomarker intelligence, image analysis, quantification and clinical reporting, built on RBIP." },

    { id:"jyotir", name:"Jyotir", category:"wisdom", status:"launch", description:"Astrology and Jyotish interpretation and personalised guidance." },
    { id:"prashna-mitra", name:"Prashna Mitra", alias:"Prashna_Mitra", category:"wisdom", status:"soon", description:"AI-assisted Prashna astrology and question-based guidance." },
    { id:"swar-pulse", name:"SwarPulse", category:"wisdom", status:"soon", description:"Live astrology intelligence." },
    { id:"nadi-intelligence", name:"Nadi", category:"wisdom", status:"launch", description:"Nadi-based interpretation and personalised intelligence." },

    { id:"academy-os", name:"Academy OS", alias:"Academy_OS", category:"platforms", status:"soon", description:"Online academy, course and learning management." },
    { id:"merchion", name:"Merchion", category:"platforms", status:"launch", description:"The content production engine of the VoiceMatrix ecosystem. Designed for AI-powered marketing content production." },
    { id:"voicematrix-admin", name:"VoiceMatrix Admin", alias:"VoiceMatrix_Admin", category:"platforms", status:"soon", description:"Centralised administration, subscriptions, users, access and platform operations." }
  ]
};
