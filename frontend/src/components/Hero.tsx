"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  ShieldCheck,
  Calendar,
  Lock,
  ArrowRight,
  Sparkles,
  CheckCircle,
  Activity,
  Heart,
  ChevronRight,
  Smile,
  Shield,
  Layers,
} from "lucide-react";

interface HeroProps {
  onOpenCrisisModal: () => void;
}

const moods = [
  { id: "calm", label: "Calm", emoji: "🌿", score: 92 },
  { id: "reflective", label: "Reflective", emoji: "💭", score: 84 },
  { id: "grounded", label: "Grounded", emoji: "⚓", score: 88 },
  { id: "tender", label: "Sensitive", emoji: "🌱", score: 76 },
];

export default function Hero({ onOpenCrisisModal }: HeroProps) {
  const [selectedMood, setSelectedMood] = useState("calm");
  const [sessionBooked, setSessionBooked] = useState(false);

  return (
    <section className="relative w-full pt-16 pb-24 md:pt-24 md:pb-32 overflow-hidden bg-primary-canvas">
      {/* Subtle organic warm-sand and mist-green ambient glow in background (adds warmth without clutter) */}
      <div className="absolute top-10 left-1/2 -translate-x-1/2 w-[1000px] h-[550px] bg-gradient-to-b from-mist-green/40 via-warm-sand/30 to-transparent rounded-full blur-3xl -z-10 pointer-events-none opacity-70" />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 lg:gap-8 items-center">
          {/* Left Column: Authoritative Copy & CTAs (~65% whitespace context) */}
          <div className="lg:col-span-7 flex flex-col items-start text-left">
            {/* Top Pill / Badge */}
            <motion.div
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.35, ease: [0.21, 0.47, 0.32, 0.98] }}
              className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-mist-green text-deep-teal border border-mist-blue/30 shadow-subtle mb-6 text-xs sm:text-sm font-semibold"
            >
              <span className="w-2 h-2 rounded-full bg-turquoise animate-pulse" />
              <span>Next-Generation Mental Health Infrastructure</span>
              <span className="text-deep-teal/40">•</span>
              <span className="text-coeus-blue font-bold">Private by Design</span>
            </motion.div>

            {/* Authoritative Main Headline */}
            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.08, ease: [0.21, 0.47, 0.32, 0.98] }}
              className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-deep-teal tracking-tight leading-[1.12] mb-6"
            >
              Total mental wellness. <br className="hidden sm:inline" />
              <span className="text-coeus-blue">Uncompromising</span> privacy.
            </motion.h1>

            {/* Generous Line Height Subheading */}
            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.16, ease: [0.21, 0.47, 0.32, 0.98] }}
              className="text-lg sm:text-xl text-deep-teal/85 leading-relaxed font-normal max-w-2xl mb-8"
            >
              COEUS is a private, clinically grounded sanctuary for your mind. Reflect daily in an encrypted private journal, check in on your mood, and book licensed therapists—engineered from day one so your vulnerable moments are never commodified.
            </motion.p>

            {/* Action Buttons */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.24, ease: [0.21, 0.47, 0.32, 0.98] }}
              className="flex flex-col sm:flex-row items-stretch sm:items-center gap-4 w-full sm:w-auto"
            >
              {/* Primary CTA in coeus-blue with tactile brightness shift */}
              <motion.a
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                href="#booking"
                className="inline-flex items-center justify-center gap-3 px-7 py-3.5 rounded-2xl bg-coeus-blue text-white font-bold text-base shadow-card hover:brightness-105 transition-tactile"
              >
                <span>Book a Clinical Session</span>
                <ArrowRight className="w-5 h-5" />
              </motion.a>

              {/* Secondary CTA */}
              <motion.a
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                href="#how-it-works"
                className="inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-2xl bg-warm-sand text-deep-teal font-semibold text-base border border-mist-blue/25 hover:bg-warm-sand/80 transition-tactile"
              >
                <span>Explore the Care Model</span>
              </motion.a>
            </motion.div>

            {/* Micro-guarantee checklist */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.5, delay: 0.32 }}
              className="mt-8 pt-8 border-t border-mist-blue/20 flex flex-wrap items-center gap-y-3 gap-x-6 text-xs sm:text-sm text-deep-teal/80 font-medium"
            >
              <div className="flex items-center gap-2">
                <CheckCircle className="w-4 h-4 text-coeus-blue" />
                <span>Zero Ads or Data Brokers</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle className="w-4 h-4 text-coeus-blue" />
                <span>Encrypted Journal &amp; HTTPS</span>
              </div>
              <div className="flex items-center gap-2">
                <CheckCircle className="w-4 h-4 text-coeus-blue" />
                <span>Vetted Clinical Psychologists</span>
              </div>
            </motion.div>
          </div>

          {/* Right Column: High-Fidelity Floating UI Layered Cards (The "Cloaked" Aesthetic) */}
          <div className="lg:col-span-5 relative mt-6 lg:mt-0 flex justify-center">
            {/* Ambient backdrop glow strictly for depth */}
            <div className="absolute inset-0 bg-gradient-to-tr from-mist-blue/20 via-turquoise/10 to-transparent rounded-3xl blur-2xl transform rotate-2 -z-10" />

            <div className="relative w-full max-w-md space-y-4">
              {/* Card 1: Main Floating Health & Reflection Card */}
              <motion.div
                initial={{ opacity: 0, y: 25 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.45, ease: [0.21, 0.47, 0.32, 0.98] }}
                whileHover={{ y: -4 }}
                className="rounded-3xl bg-primary-canvas p-6 shadow-floating border border-mist-blue/25 transition-lift"
              >
                {/* Header inside card */}
                <div className="flex items-center justify-between pb-4 border-b border-mist-blue/15 mb-5">
                  <div className="flex items-center gap-2.5">
                    <div className="w-8 h-8 rounded-lg bg-mist-green flex items-center justify-center border border-mist-blue/30">
                      <Activity className="w-4 h-4 text-coeus-blue" />
                    </div>
                    <div>
                      <h2 className="text-sm font-bold text-deep-teal leading-none">Daily Vital Reflection</h2>
                      <span className="text-[11px] text-deep-teal/60 font-medium">Session #42 • Encrypted</span>
                    </div>
                  </div>
                  <span className="px-2.5 py-1 rounded-full bg-mist-green text-deep-teal text-[11px] font-bold border border-mist-blue/20">
                    Active Sanctuary
                  </span>
                </div>

                {/* Mood Selector Pills */}
                <p className="text-xs font-semibold text-deep-teal/70 uppercase tracking-wider mb-2.5">
                  Select Current Resonance
                </p>
                <div className="grid grid-cols-4 gap-2 mb-5">
                  {moods.map((m) => (
                    <button
                      key={m.id}
                      onClick={() => setSelectedMood(m.id)}
                      className={`flex flex-col items-center py-2.5 px-1.5 rounded-xl border text-xs transition-all ${
                        selectedMood === m.id
                          ? "bg-mist-green border-coeus-blue text-deep-teal font-bold shadow-subtle scale-102"
                          : "bg-primary-canvas border-mist-blue/20 text-deep-teal/70 hover:border-mist-blue/50"
                      }`}
                    >
                      <span className="text-lg mb-1">{m.emoji}</span>
                      <span className="truncate w-full text-center text-[11px]">{m.label}</span>
                    </button>
                  ))}
                </div>

                {/* Gentle Waveform Pulse */}
                <div className="p-3.5 rounded-2xl bg-warm-sand/50 border border-mist-blue/20 mb-4">
                  <div className="flex items-center justify-between text-xs font-semibold text-deep-teal mb-2">
                    <span className="flex items-center gap-1.5">
                      <span className="w-2 h-2 rounded-full bg-turquoise" />
                      Weekly Equilibrium
                    </span>
                    <span className="text-coeus-blue font-bold">+18% Peacefulness</span>
                  </div>
                  {/* Calming wave SVG */}
                  <svg className="w-full h-10 text-coeus-blue/60 overflow-visible" viewBox="0 0 300 40">
                    <path
                      d="M0 20 Q 37.5 5, 75 20 T 150 20 T 225 20 T 300 20"
                      fill="none"
                      stroke="#3E7189"
                      strokeWidth="2.5"
                      strokeLinecap="round"
                    />
                    <circle cx="150" cy="20" r="4" fill="#4FC1B8" />
                  </svg>
                </div>

                {/* Lock Status Pill */}
                <div className="flex items-center justify-between pt-3 border-t border-mist-blue/15 text-[11px] text-deep-teal/70">
                  <span className="flex items-center gap-1.5">
                    <Lock className="w-3.5 h-3.5 text-coeus-blue" />
                    <span>Encrypted &amp; Private</span>
                  </span>
                  <span className="font-semibold text-deep-teal">Zero Trace</span>
                </div>
              </motion.div>

              {/* Card 2: Floating Overlapping Appointment Card */}
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.45, delay: 0.15, ease: [0.21, 0.47, 0.32, 0.98] }}
                whileHover={{ y: -3 }}
                className="rounded-2xl bg-mist-green p-4 shadow-card border border-mist-blue/30 transition-lift flex items-center justify-between"
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-primary-canvas border border-mist-blue/30 flex items-center justify-center shrink-0">
                    <Calendar className="w-5 h-5 text-coeus-blue" />
                  </div>
                  <div>
                    <div className="flex items-center gap-1.5">
                      <h4 className="text-xs font-bold text-deep-teal">Dr. Evelyn Vance, PsyD</h4>
                      <span className="w-1.5 h-1.5 rounded-full bg-calm-amber" />
                    </div>
                    <p className="text-[11px] text-deep-teal/75">
                      {sessionBooked ? "Confirmed via Calendly" : "Tomorrow • 2:00 PM (30 min)"}
                    </p>
                  </div>
                </div>

                <button
                  onClick={() => setSessionBooked(!sessionBooked)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-tactile ${
                    sessionBooked
                      ? "bg-primary-canvas text-deep-teal border border-coeus-blue"
                      : "bg-coeus-blue text-white hover:brightness-105"
                  }`}
                >
                  {sessionBooked ? "Confirmed ✓" : "Confirm Slot"}
                </button>
              </motion.div>

              {/* Floating Shield Pill */}
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.4, delay: 0.25 }}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary-canvas text-deep-teal border border-mist-blue/40 shadow-card text-xs font-bold -mt-2 ml-4"
              >
                <ShieldCheck className="w-4 h-4 text-coeus-blue" />
                <span>Zero Cloud Decryption. HIPAA Aligned.</span>
              </motion.div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
