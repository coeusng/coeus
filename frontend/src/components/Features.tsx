"use client";

import React, { useState } from "react";
import { motion } from "framer-motion";
import {
  Lock,
  ShieldAlert,
  Calendar,
  Sparkles,
  FileText,
  UserCheck,
  CheckCircle2,
  KeyRound,
  EyeOff,
  Flame,
  Activity,
  HeartPulse,
} from "lucide-react";

export default function Features() {
  const [journalText, setJournalText] = useState(
    "Finding space today felt hard at first, but taking twenty minutes away from digital noise restored my focus. I feel lighter."
  );
  const [isEncrypted, setIsEncrypted] = useState(true);

  return (
    <section id="features" className="py-24 bg-warm-sand/30 relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <div className="text-center max-w-3xl mx-auto mb-16">
          <motion.div
            initial={{ opacity: 0, y: 15 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.35 }}
            className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-mist-green text-deep-teal border border-mist-blue/30 text-xs font-bold uppercase tracking-wider mb-4"
          >
            <span>White-Glove Architecture</span>
          </motion.div>

          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.08 }}
            className="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-deep-teal tracking-tight mb-6"
          >
            Clinical depth, cloaked in complete confidentiality.
          </motion.h2>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.16 }}
            className="text-lg text-deep-teal/80 leading-relaxed font-normal"
          >
            Every component is engineered to eliminate cognitive friction and ensure your private self remains entirely your own.
          </motion.p>
        </div>

        {/* Bento Grid: 2 Large Cards on Top, 2 Balanced Cards Below */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Card 1: The Private Journal (7 cols) */}
          <motion.div
            initial={{ opacity: 0, y: 25 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ duration: 0.45 }}
            whileHover={{ y: -4 }}
            className="lg:col-span-7 rounded-3xl bg-primary-canvas p-8 shadow-card hover:shadow-card-hover border border-mist-blue/25 transition-lift flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between mb-6">
                <div className="w-12 h-12 rounded-2xl bg-mist-green border border-mist-blue/30 flex items-center justify-center">
                  <FileText className="w-6 h-6 text-coeus-blue" />
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setIsEncrypted(!isEncrypted)}
                    className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-mist-green text-deep-teal text-xs font-bold border border-mist-blue/30 hover:border-coeus-blue transition-colors"
                  >
                    {isEncrypted ? (
                      <>
                        <Lock className="w-3.5 h-3.5 text-coeus-blue" />
                        <span>Client Encrypted</span>
                      </>
                    ) : (
                      <>
                        <EyeOff className="w-3.5 h-3.5 text-calm-amber" />
                        <span>Decrypted View</span>
                      </>
                    )}
                  </button>
                </div>
              </div>

              <h3 className="text-2xl font-bold text-deep-teal tracking-tight mb-2">
                Your Private Journal
              </h3>
              <p className="text-sm text-deep-teal/80 leading-relaxed mb-6 font-normal">
                Your entries are encrypted before they are stored, and your journal is never shown to your therapist. They see only the mood check-ins and assessments you complete.
              </p>

              {/* Interactive Journal Card Mockup */}
              <div className="rounded-2xl bg-mist-green/40 p-5 border border-mist-blue/25 mb-4">
                <div className="flex items-center justify-between text-xs font-semibold text-deep-teal/70 pb-3 border-b border-mist-blue/15 mb-3">
                  <span className="flex items-center gap-1.5">
                    <span className="w-2 h-2 rounded-full bg-turquoise" />
                    Entry #108 — Evening Reflection
                  </span>
                  <span>Encrypted at rest</span>
                </div>

                <div className="relative font-mono text-xs sm:text-sm text-deep-teal leading-relaxed min-h-[70px]">
                  {isEncrypted ? (
                    <span className="text-deep-teal/60 break-all select-none">
                      7f3a9e01bc4d92a188f20384a2c7104d55b89a3190fc2e87a912bb01c74128df0284ab92cd0188
                      <br />
                      <span className="text-coeus-blue font-bold font-sans text-xs">
                        [Hardware Cryptographic Token Active]
                      </span>
                    </span>
                  ) : (
                    <span>{journalText}</span>
                  )}
                </div>
              </div>
            </div>

            <div className="pt-4 border-t border-mist-blue/20 flex items-center justify-between text-xs text-deep-teal/70">
              <span>Delete your account and data anytime</span>
              <span className="font-semibold text-deep-teal">Zero Leakage</span>
            </div>
          </motion.div>

          {/* Card 2: Clinical Triage & Therapist Oversight (5 cols) */}
          <motion.div
            initial={{ opacity: 0, y: 25 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ duration: 0.45, delay: 0.1 }}
            whileHover={{ y: -4 }}
            className="lg:col-span-5 rounded-3xl bg-primary-canvas p-8 shadow-card hover:shadow-card-hover border border-mist-blue/25 transition-lift flex flex-col justify-between"
          >
            <div>
              <div className="w-12 h-12 rounded-2xl bg-warm-sand border border-mist-blue/30 flex items-center justify-center mb-6">
                <UserCheck className="w-6 h-6 text-coeus-blue" />
              </div>

              <span className="px-3 py-1 rounded-full bg-warm-sand text-deep-teal text-xs font-bold border border-mist-blue/25 inline-block mb-3">
                Clinical Hub
              </span>

              <h3 className="text-2xl font-bold text-deep-teal tracking-tight mb-2">
                Triage Without Surveillance
              </h3>
              <p className="text-sm text-deep-teal/80 leading-relaxed mb-6 font-normal">
                Clinicians monitor structured wellness trends and session notes without rummaging through your unedited journal entries.
              </p>

              {/* Triage Mini-Preview */}
              <div className="space-y-2.5 mb-4">
                <div className="p-3 rounded-xl bg-mist-green border border-mist-blue/25 flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <Activity className="w-4 h-4 text-coeus-blue" />
                    <span className="font-bold text-deep-teal">Intake Assessment</span>
                  </div>
                  <span className="text-coeus-blue font-bold">Standard Risk Tier</span>
                </div>

                <div className="p-3 rounded-xl bg-warm-sand/60 border border-mist-blue/25 flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-coeus-blue" />
                    <span className="font-bold text-deep-teal">Bi-weekly Check-in</span>
                  </div>
                  <span className="text-deep-teal/70 font-semibold">Completed</span>
                </div>
              </div>
            </div>

            <div className="pt-4 border-t border-mist-blue/20 flex items-center justify-between text-xs text-deep-teal/70">
              <span>Encrypted Session Notes</span>
              <span className="font-semibold text-deep-teal">HIPAA Compliant</span>
            </div>
          </motion.div>

          {/* Card 3: Built-in Session Booking (5 cols) */}
          <motion.div
            initial={{ opacity: 0, y: 25 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ duration: 0.45, delay: 0.15 }}
            whileHover={{ y: -4 }}
            className="lg:col-span-5 rounded-3xl bg-primary-canvas p-8 shadow-card hover:shadow-card-hover border border-mist-blue/25 transition-lift flex flex-col justify-between"
          >
            <div>
              <div className="w-12 h-12 rounded-2xl bg-mist-green border border-mist-blue/30 flex items-center justify-center mb-6">
                <Calendar className="w-6 h-6 text-coeus-blue" />
              </div>

              <h3 className="text-2xl font-bold text-deep-teal tracking-tight mb-2">
                Embedded Session Booking
              </h3>
              <p className="text-sm text-deep-teal/80 leading-relaxed mb-6 font-normal">
                No third-party redirects or lost tabs. See your therapist's open hours and book a session directly from your private dashboard.
              </p>

              <div className="p-4 rounded-2xl bg-mist-green/40 border border-mist-blue/25 mb-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-deep-teal">Available Windows</span>
                  <span className="text-xs text-coeus-blue font-bold">This Week</span>
                </div>
                <div className="flex gap-2">
                  <span className="px-3 py-1.5 rounded-lg bg-primary-canvas border border-coeus-blue text-xs font-bold text-deep-teal">
                    Wed 10:00 AM
                  </span>
                  <span className="px-3 py-1.5 rounded-lg bg-primary-canvas border border-mist-blue/30 text-xs font-semibold text-deep-teal/80">
                    Thu 3:30 PM
                  </span>
                  <span className="px-3 py-1.5 rounded-lg bg-primary-canvas border border-mist-blue/30 text-xs font-semibold text-deep-teal/80">
                    Fri 1:00 PM
                  </span>
                </div>
              </div>
            </div>

            <div className="pt-4 border-t border-mist-blue/20 flex items-center justify-between text-xs text-deep-teal/70">
              <span>Instant Calendar Sync</span>
              <span className="font-semibold text-deep-teal">Encrypted in Transit</span>
            </div>
          </motion.div>

          {/* Card 4: De-escalation Protocol (No Alarm Red) (7 cols) */}
          <motion.div
            initial={{ opacity: 0, y: 25 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ duration: 0.45, delay: 0.2 }}
            whileHover={{ y: -4 }}
            className="lg:col-span-7 rounded-3xl bg-mist-green p-8 shadow-card hover:shadow-card-hover border-2 border-calm-amber/60 transition-lift flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between mb-6">
                <div className="w-12 h-12 rounded-2xl bg-primary-canvas border border-calm-amber/50 flex items-center justify-center">
                  <HeartPulse className="w-6 h-6 text-calm-amber" />
                </div>
                <span className="px-3.5 py-1 rounded-full bg-primary-canvas text-deep-teal text-xs font-bold border border-calm-amber">
                  Anxiety-Reducing Protocol
                </span>
              </div>

              <h3 className="text-2xl font-bold text-deep-teal tracking-tight mb-2">
                Crisis Interfaces Designed to Calm, Not Alarm
              </h3>
              <p className="text-sm text-deep-teal/85 leading-relaxed mb-6 font-normal">
                Standard platforms flash jarring red error banners that escalate panic. At COEUS, crisis screens utilize deep-teal typography on gentle mist-green with calm-amber accents, providing instant stabilization and verified hotline connections.
              </p>

              <div className="p-4 rounded-2xl bg-primary-canvas border border-mist-blue/30 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="w-3 h-3 rounded-full bg-calm-amber" />
                  <span className="text-xs font-bold text-deep-teal">
                    988 Crisis Lifeline + Grounding Breath Engine
                  </span>
                </div>
                <span className="text-xs font-extrabold text-coeus-blue">Always Active</span>
              </div>
            </div>

            <div className="pt-4 border-t border-mist-blue/20 flex items-center justify-between text-xs text-deep-teal/80 mt-4">
              <span>Psychologically vetted de-escalation color theory</span>
              <span className="font-semibold text-deep-teal">Zero Red Banners</span>
            </div>
          </motion.div>
        </div>
      </div>
    </section>
  );
}
