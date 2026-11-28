import React from "react";
import Header from "@/components/site/Header";
import Footer from "@/components/site/Footer";

const WORKSHOPS = [
  {
    id: "1",
    title: "Nakshatra Frequency Activation Workshop",
    description: "Learn to use your voice to align with the specific vibrational frequencies of your birth Nakshatra.",
    date: "December 15, 2026",
    duration: "2 hours",
    price: 2999,
  },
  {
    id: "2",
    title: "Mind Body Revive: Inner Genie Live",
    description: "A 90-minute immersive group session working with the Inner Genie commands and cellular memory erasure.",
    date: "December 20, 2026",
    duration: "90 mins",
    price: 1999,
  }
];

export default function Workshops() {
  return (
    <div className="min-h-screen bg-slate-50">
      <Header />
      <main className="container mx-auto px-4 py-16">
        <h1 className="text-4xl font-bold text-center mb-12">Upcoming Workshops</h1>
        <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          {WORKSHOPS.map((w) => (
            <div key={w.id} className="bg-white p-6 rounded-xl shadow-md border border-slate-200">
              <h2 className="text-2xl font-semibold mb-2">{w.title}</h2>
              <p className="text-slate-600 mb-4">{w.description}</p>
              <div className="flex justify-between text-sm text-slate-500 mb-4">
                <span>{w.date} · {w.duration}</span>
                <span className="font-bold text-primary">₹{w.price}</span>
              </div>
              <button className="w-full bg-primary text-white py-2 rounded-lg">Book Now</button>
            </div>
          ))}
        </div>
      </main>
      <Footer />
    </div>
  );
}
