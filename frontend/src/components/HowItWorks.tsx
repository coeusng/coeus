"use client";

import React from "react";
import { motion } from "framer-motion";
import { Lock, Sparkles, UserCheck, CalendarCheck, ShieldCheck, HeartHandshake, ArrowRight } from "lucide-react";

const steps = [
  {
    step: "01",
    title: "Private, Gentle Intake",
    description:
      "A short check-in helps us understand how you're doing and whether you need urgent support. Your journal is encrypted and stays private from your therapist.",
    badge: "Private by Design",
    accentColor: "bg-mist-green",
    icon: Lock,
    detail: "Encrypted journal & HTTPS",
  },
  {
    step: "02",
    title: "Reflective Health & Clinical Triage",
    description:
      "Track your emotional state and journal daily. Regular check-ins surface signs of burnout or distress early, so your therapist can support you sooner.",
    badge: "Longitudinal Insights",
    accentColor: "bg-warm-sand",
    icon: HeartHandshake,
    detail: "Proactive care thresholds",
  },
  {
    step: "03",
    title: "Integrated Session Scheduling",
    description:
      "When you're ready for clinical support, choose a licensed therapist and book an open slot directly in your COEUS dashboard.",
    badge: "Direct Continuity",
    accentColor: "bg-mist-green",
    icon: CalendarCheck,
    detail: "Built-in session booking",
  },
];

export default function HowItWorks() {
  return (
    <section id="how-it-works" className="py-24 bg-primary-canvas relative">
      {/* Subtle Mist-Blue Divider */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="w-full h-px bg-mist-blue/20 mb-20" />

        {/* Section Header */}
        <div className="max-w-3xl mb-16">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.35, ease: [0.21, 0.47, 0.32, 0.98] }}
            className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-mist-green text-deep-teal border border-mist-blue/30 text-xs font-bold uppercase tracking-wider mb-4"
          >
            <span>The Architecture of Dignity</span>
          </motion.div>

          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.08, ease: [0.21, 0.47, 0.32, 0.98] }}
            className="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-deep-teal tracking-tight mb-6"
          >
            How COEUS protects your mind from intake to aftercare.
          </motion.h2>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.16, ease: [0.21, 0.47, 0.32, 0.98] }}
            className="text-lg text-deep-teal/80 leading-relaxed font-normal"
          >
            Traditional telehealth platforms monetize your diagnosis through ad retargeting and commercial analytics. COEUS replaces corporate surveillance with mathematical privacy.
          </motion.p>
        </div>

        {/* 3 Floating Cards with Staggered Scroll Reveal and Tactile Hover Lift */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {steps.map((item, index) => {
            const Icon = item.icon;
            return (
              <motion.div
                key={item.step}
                initial={{ opacity: 0, y: 25 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-60px" }}
                transition={{
                  duration: 0.4,
                  delay: index * 0.12,
                  ease: [0.21, 0.47, 0.32, 0.98],
                }}
                whileHover={{ y: -4 }}
                className="relative rounded-3xl bg-primary-canvas p-8 shadow-card hover:shadow-card-hover border border-mist-blue/25 transition-lift flex flex-col justify-between"
              >
                <div>
                  {/* Step number and badge */}
                  <div className="flex items-center justify-between mb-8">
                    <span className="text-3xl font-extrabold text-coeus-blue/30 tracking-tight">
                      {item.step}
                    </span>
                    <span className="px-3 py-1 rounded-full bg-mist-green text-deep-teal text-xs font-bold border border-mist-blue/25">
                      {item.badge}
                    </span>
                  </div>

                  {/* Icon Container with subtle warmth or mist backdrop */}
                  <div className="w-14 h-14 rounded-2xl bg-mist-green border border-mist-blue/30 flex items-center justify-center mb-6">
                    <Icon className="w-7 h-7 text-coeus-blue" />
                  </div>

                  {/* Title & Description */}
                  <h3 className="text-xl font-bold text-deep-teal mb-3 tracking-tight">
                    {item.title}
                  </h3>
                  <p className="text-sm text-deep-teal/80 leading-relaxed mb-6 font-normal">
                    {item.description}
                  </p>
                </div>

                {/* Subtle Divider and Tag */}
                <div className="pt-4 border-t border-mist-blue/20 flex items-center justify-between text-xs text-deep-teal/70 font-medium">
                  <span>{item.detail}</span>
                  <div className="w-2 h-2 rounded-full bg-turquoise" />
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
