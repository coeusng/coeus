"use client";

import React, { useState, useEffect } from "react";
import Script from "next/script";
import { motion } from "framer-motion";
import { Calendar, ShieldCheck, CheckCircle2, Lock, ArrowRight, Sparkles } from "lucide-react";

export default function BookingSection() {
  const [hasSubscription, setHasSubscription] = useState(true);

  return (
    <section id="booking" className="py-24 bg-primary-canvas relative">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="max-w-3xl mx-auto text-center mb-12">
          <motion.div
            initial={{ opacity: 0, y: 15 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.35 }}
            className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-mist-green text-deep-teal border border-mist-blue/30 text-xs font-bold uppercase tracking-wider mb-4"
          >
            <span>Seamless Continuity</span>
          </motion.div>

          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.08 }}
            className="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-deep-teal tracking-tight mb-4"
          >
            Book your confidential session.
          </motion.h2>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.16 }}
            className="text-lg text-deep-teal/80 leading-relaxed font-normal"
          >
            Select a verified time directly on our embedded scheduler. No redirects, no data handoffs.
          </motion.p>
        </div>

        {/* Floating High-Fidelity Card enclosing the Calendly Scheduler */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, margin: "-80px" }}
          transition={{ duration: 0.45, ease: [0.21, 0.47, 0.32, 0.98] }}
          className="max-w-4xl mx-auto rounded-3xl bg-primary-canvas p-6 sm:p-10 shadow-floating border border-mist-blue/30"
        >
          {/* Card Topbar Info */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 mb-6 border-b border-mist-blue/20">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 rounded-2xl bg-mist-green border border-mist-blue/30 flex items-center justify-center shrink-0">
                <Calendar className="w-6 h-6 text-coeus-blue" />
              </div>
              <div>
                <h3 className="text-lg font-bold text-deep-teal flex items-center gap-2">
                  <span>30-Minute Consultation & Triage</span>
                  <span className="w-2 h-2 rounded-full bg-turquoise" />
                </h3>
                <p className="text-xs text-deep-teal/70 font-medium">
                  With Licensed Provider • Encrypted Audio/Video Room
                </p>
              </div>
            </div>

            {/* Subscription Status Tag */}
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-mist-green border border-mist-blue/30 text-xs font-bold text-deep-teal">
                <ShieldCheck className="w-4 h-4 text-coeus-blue" />
                <span>Subscription Verified</span>
              </div>
            </div>
          </div>

          {/* Embedded Calendly Scheduler Container */}
          <div className="w-full rounded-2xl overflow-hidden bg-primary-canvas border border-mist-blue/20">
            <div
              className="calendly-inline-widget w-full"
              data-url="https://calendly.com/wodidiepreye04/30min"
              style={{ minWidth: "320px", height: "700px" }}
            />
          </div>

          {/* Bottom Security Guarantee */}
          <div className="mt-6 pt-6 border-t border-mist-blue/20 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-deep-teal/75">
            <div className="flex items-center gap-2">
              <Lock className="w-4 h-4 text-coeus-blue" />
              <span>Direct HIPAA-compliant calendar sync. Your identity is never broadcast.</span>
            </div>
            <a
              href="#pricing"
              className="font-bold text-coeus-blue hover:underline"
            >
              Manage Care Membership →
            </a>
          </div>
        </motion.div>
      </div>

      {/* Calendly external script */}
      <Script
        src="https://assets.calendly.com/assets/external/widget.js"
        strategy="lazyOnload"
      />
    </section>
  );
}
