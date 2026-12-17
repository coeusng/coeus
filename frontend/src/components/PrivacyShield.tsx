"use client";

import React from "react";
import { motion } from "framer-motion";
import { ShieldCheck, Lock, EyeOff, Check, X, Shield, Key } from "lucide-react";

const comparisons = [
  {
    feature: "Diagnostic & Mood Data",
    traditional: "Logged on unencrypted cloud DBs, often monetized",
    coeus: "Journal encrypted at rest; all traffic encrypted over HTTPS",
  },
  {
    feature: "Ad Trackers & Meta Pixels",
    traditional: "Found on 98% of popular telehealth websites",
    coeus: "No ad trackers or marketing pixels",
  },
  {
    feature: "Therapist Clinical Notes",
    traditional: "Open to clinic administrators and billing third-parties",
    coeus: "Visible only to your care team, never to advertisers",
  },
  {
    feature: "Identity Shredding",
    traditional: "Permanent retention in central corporate database",
    coeus: "Delete your account and its data yourself, anytime",
  },
];

export default function PrivacyShield() {
  return (
    <section id="security" className="py-24 bg-primary-canvas relative">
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
            <span>The Cloaked Standard</span>
          </motion.div>

          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.08 }}
            className="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-deep-teal tracking-tight mb-6"
          >
            Why mental health demands real privacy.
          </motion.h2>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.16 }}
            className="text-lg text-deep-teal/80 leading-relaxed font-normal"
          >
            Your most intimate thoughts are not commercial fodder. We built COEUS from the ground up so even a court order cannot reveal data we physically cannot decrypt.
          </motion.p>
        </div>

        {/* Comparison Floating Card */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-80px" }}
          transition={{ duration: 0.45 }}
          className="rounded-3xl bg-primary-canvas p-6 sm:p-10 shadow-floating border border-mist-blue/30 overflow-hidden"
        >
          <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-center pb-8 border-b border-mist-blue/20">
            <div className="md:col-span-4">
              <span className="text-xs font-bold uppercase tracking-wider text-deep-teal/60">
                Privacy Architecture
              </span>
              <h3 className="text-xl font-bold text-deep-teal mt-1">
                Structural Comparison
              </h3>
            </div>
            <div className="md:col-span-4 text-xs font-bold uppercase tracking-wider text-deep-teal/60 hidden md:block">
              Typical Telehealth Apps
            </div>
            <div className="md:col-span-4 text-xs font-bold uppercase tracking-wider text-coeus-blue hidden md:block flex items-center gap-1.5">
              <span>COEUS Sanctuary Model</span>
              <span className="w-2 h-2 rounded-full bg-turquoise" />
            </div>
          </div>

          <div className="divide-y divide-mist-blue/15">
            {comparisons.map((row, index) => (
              <motion.div
                key={row.feature}
                initial={{ opacity: 0, y: 15 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.35, delay: index * 0.08 }}
                className="py-5 grid grid-cols-1 md:grid-cols-12 gap-4 items-center"
              >
                <div className="md:col-span-4 font-bold text-sm text-deep-teal">
                  {row.feature}
                </div>

                <div className="md:col-span-4 text-xs text-deep-teal/70 flex items-start gap-2 bg-warm-sand/30 md:bg-transparent p-3 md:p-0 rounded-xl">
                  <span className="w-4 h-4 rounded-full bg-warm-sand border border-mist-blue/30 flex items-center justify-center shrink-0 mt-0.5 text-deep-teal text-[10px] font-bold">
                    ✕
                  </span>
                  <span>{row.traditional}</span>
                </div>

                <div className="md:col-span-4 text-xs text-deep-teal font-semibold flex items-start gap-2 bg-mist-green p-3 rounded-xl border border-mist-blue/25">
                  <span className="w-4 h-4 rounded-full bg-coeus-blue text-white flex items-center justify-center shrink-0 mt-0.5 text-[10px] font-bold">
                    ✓
                  </span>
                  <span>{row.coeus}</span>
                </div>
              </motion.div>
            ))}
          </div>

          {/* Bottom highlight pill */}
          <div className="mt-8 pt-6 border-t border-mist-blue/20 flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2 text-xs text-deep-teal/80">
              <Key className="w-4 h-4 text-coeus-blue" />
              <span>Independent security audits verified annually. Zero vendor lock-in.</span>
            </div>
            <span className="text-xs font-bold text-coeus-blue">
              Download Audit Whitepaper →
            </span>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
