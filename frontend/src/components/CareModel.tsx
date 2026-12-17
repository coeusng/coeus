"use client";

import React from "react";
import { motion } from "framer-motion";
import { ShieldCheck, HeartPulse, Stethoscope, UserCheck, CheckCircle2, ArrowRight } from "lucide-react";

export default function CareModel() {
  return (
    <section id="care-model" className="py-24 bg-primary-canvas relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          {/* Left Column: Visual Card Showcase */}
          <div className="lg:col-span-6 relative">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              whileInView={{ opacity: 1, x: 0 }}
              viewport={{ once: true, margin: "-60px" }}
              transition={{ duration: 0.45, ease: [0.21, 0.47, 0.32, 0.98] }}
              className="rounded-3xl bg-warm-sand/40 p-8 border border-mist-blue/30 shadow-card"
            >
              <div className="flex items-center gap-3 mb-6">
                <div className="w-12 h-12 rounded-2xl bg-mist-green border border-mist-blue/30 flex items-center justify-center">
                  <Stethoscope className="w-6 h-6 text-coeus-blue" />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-deep-teal">Clinical Care Standard</h3>
                  <p className="text-xs text-deep-teal/70">Continuous longitudinal patient safety</p>
                </div>
              </div>

              {/* Triage Protocol Layers */}
              <div className="space-y-4">
                <div className="p-4 rounded-2xl bg-primary-canvas border border-mist-blue/25 shadow-subtle flex items-start gap-3">
                  <div className="w-6 h-6 rounded-full bg-mist-green flex items-center justify-center shrink-0 mt-0.5">
                    <span className="text-xs font-bold text-deep-teal">1</span>
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-deep-teal">Continuous Emotional Baseline</h4>
                    <p className="text-xs text-deep-teal/75 mt-1 leading-relaxed">
                      Daily micro-check-ins map longitudinal stability, identifying sub-clinical anxiety or low mood weeks before acute episodes occur.
                    </p>
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-primary-canvas border border-mist-blue/25 shadow-subtle flex items-start gap-3">
                  <div className="w-6 h-6 rounded-full bg-mist-green flex items-center justify-center shrink-0 mt-0.5">
                    <span className="text-xs font-bold text-deep-teal">2</span>
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-deep-teal">Flagged Patient Safety Net</h4>
                    <p className="text-xs text-deep-teal/75 mt-1 leading-relaxed">
                      When scores indicate elevated clinical risk, the platform surfaces proactive de-escalation protocols and prompts session booking.
                    </p>
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-primary-canvas border border-mist-blue/25 shadow-subtle flex items-start gap-3">
                  <div className="w-6 h-6 rounded-full bg-mist-green flex items-center justify-center shrink-0 mt-0.5">
                    <span className="text-xs font-bold text-deep-teal">3</span>
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-deep-teal">Therapist Collaborative Workspace</h4>
                    <p className="text-xs text-deep-teal/75 mt-1 leading-relaxed">
                      Assigned clinicians record clinical impressions and review longitudinal stability in an isolated, secure clinician dashboard.
                    </p>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>

          {/* Right Column: Copy & Details */}
          <div className="lg:col-span-6 flex flex-col items-start">
            <motion.div
              initial={{ opacity: 0, y: 15 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.35 }}
              className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-mist-green text-deep-teal border border-mist-blue/30 text-xs font-bold uppercase tracking-wider mb-4"
            >
              <span>Vetted Mental Health Professionals</span>
            </motion.div>

            <motion.h2
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.4, delay: 0.08 }}
              className="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-deep-teal tracking-tight mb-6"
            >
              Real clinicians. Real continuity. Zero clinical compromises.
            </motion.h2>

            <motion.p
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-50px" }}
              transition={{ duration: 0.4, delay: 0.16 }}
              className="text-lg text-deep-teal/80 leading-relaxed font-normal mb-8"
            >
              We do not replace human empathy with synthetic chatbots. COEUS uses simple, transparent check-ins (mood tracking, PHQ-9 and GAD-7) and clinical risk flags that help you and your therapist work together more effectively.
            </motion.p>

            <div className="space-y-4 mb-8">
              <div className="flex items-center gap-3">
                <CheckCircle2 className="w-5 h-5 text-coeus-blue shrink-0" />
                <span className="text-sm font-semibold text-deep-teal">
                  100% Licensed & credentialed psychologists, LCSWs, and psychiatrists
                </span>
              </div>
              <div className="flex items-center gap-3">
                <CheckCircle2 className="w-5 h-5 text-coeus-blue shrink-0" />
                <span className="text-sm font-semibold text-deep-teal">
                  Continuity of care: see the same trusted provider every session
                </span>
              </div>
              <div className="flex items-center gap-3">
                <CheckCircle2 className="w-5 h-5 text-coeus-blue shrink-0" />
                <span className="text-sm font-semibold text-deep-teal">
                  Zero invasive surveillance: therapists never see your raw diary entries
                </span>
              </div>
            </div>

            <motion.a
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              href="#booking"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-2xl bg-coeus-blue text-white font-bold text-sm shadow-card hover:brightness-105 transition-tactile"
            >
              <span>Schedule a Clinical Intake</span>
              <ArrowRight className="w-4 h-4" />
            </motion.a>
          </div>
        </div>
      </div>
    </section>
  );
}
