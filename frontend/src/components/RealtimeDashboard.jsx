import React, { useState } from 'react';
import { motion } from 'framer-motion';

export default function RealtimeDashboard() {
  const [activeOctave, setActiveOctave] = useState(4);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  // Handle file upload
  const handleFileUpload = async (event) => {
    const file = event.target.files[0];
    if (!file) return;

    setLoading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      // Point this to your backend URL
      const response = await fetch('http://localhost:8000/api/analyze_v2', {
        method: 'POST',
        body: formData,
      });
      const result = await response.json();
      setData(result.octaves);
    } catch (error) {
      console.error("Error analyzing voice:", error);
      alert("Failed to analyze audio.");
    } finally {
      setLoading(false);
    }
  };

  // If no data yet, show an upload screen
  if (!data) {
    return (
      <div className="min-h-screen bg-[#0A0A0A] text-white flex flex-col items-center justify-center p-8">
        <h1 className="font-serif text-4xl mb-6">Upload Recording for Analysis</h1>
        <input 
          type="file" 
          accept="audio/*" 
          onChange={handleFileUpload} 
          className="bg-[#111] border border-[#D4AF37] p-4 rounded text-[#D4AF37] cursor-pointer hover:bg-[#1a1a1a] transition"
        />
        {loading && <p className="mt-4 text-gray-400">Analyzing audio... This takes about 10 seconds.</p>}
      </div>
    );
  }

  const currentData = data[activeOctave];
  const getStatusColor = (status) => {
    switch (status) {
      case 'hyperactive': return 'bg-red-500';
      case 'high': return 'bg-orange-500';
      case 'normal': return 'bg-emerald-500';
      case 'low': return 'bg-yellow-500';
      case 'weak': return 'bg-gray-600';
      case 'missing': return 'bg-transparent';
      default: return 'bg-gray-500';
    }
  };

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white font-sans selection:bg-[#D4AF37] selection:text-black">
      
      <header className="flex justify-between items-center p-8 border-b border-gray-800">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-[#D4AF37] rounded-full flex items-center justify-center text-black font-bold">V</div>
          <span className="font-serif text-xl tracking-widest">VOICEMATRIX AI</span>
        </div>
        <button onClick={() => setData(null)} className="text-xs tracking-widest text-[#D4AF37] border border-[#D4AF37] px-4 py-2 rounded-full hover:bg-[#D4AF37] hover:text-black transition">
          UPLOAD NEW FILE
        </button>
      </header>

      <section className="border-b border-gray-800 py-16 bg-[#050505]">
        <div className="max-w-4xl mx-auto px-8">
          
          <div className="text-center mb-12">
            <h2 className="font-serif text-4xl">Twelve signals. <br/><span className="italic text-[#D4AF37]">One professional pattern.</span></h2>
          </div>

          <div className="flex justify-center gap-4 mb-12">
            {[4, 5, 6].map(oct => (
              <button 
                key={oct}
                onClick={() => setActiveOctave(oct)}
                className={`px-6 py-2 rounded-full text-sm tracking-wider transition-all ${activeOctave === oct ? 'bg-[#D4AF37] text-black font-bold' : 'border border-gray-700 text-gray-400 hover:border-[#D4AF37]'}`}
              >
                OCTAVE {oct}
              </button>
            ))}
          </div>
          
          <div className="mb-4 flex justify-between text-xs text-gray-500 tracking-widest">
             <span>{currentData.name.toUpperCase()}</span>
             <span>AVERAGE HITS: {currentData.average}</span>
          </div>

          <div className="space-y-4">
            {currentData.notes.map((item, index) => (
              <div key={index} className="grid grid-cols-12 gap-4 items-center group">
                <div className="col-span-3 text-right">
                  <span className="text-sm font-semibold text-gray-300">{item.nakshatra}</span>
                  <span className="text-xs text-gray-600 block">{item.note} Note</span>
                </div>
                
                <div className="col-span-7 h-1.5 bg-gray-900 rounded-full overflow-hidden">
                  <motion.div 
                    initial={{ width: 0 }}
                    animate={{ width: `${item.percent}%` }}
                    transition={{ duration: 0.8, ease: "easeOut" }}
                    className={`h-full ${getStatusColor(item.status)}`}
                  />
                </div>

                <div className="col-span-2 flex items-center justify-between">
                  <span className="text-xs text-gray-500 uppercase tracking-wider">{item.hits} hits</span>
                  <span className={`text-[10px] px-2 py-1 rounded border ${
                    item.status === 'normal' ? 'border-emerald-500/30 text-emerald-400 bg-emerald-500/10' : 
                    item.status === 'hyperactive' ? 'border-red-500/30 text-red-400 bg-red-500/10' : 
                    'border-gray-700 text-gray-500'
                  }`}>
                    {item.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
          
        </div>
      </section>
    </div>
  );
}