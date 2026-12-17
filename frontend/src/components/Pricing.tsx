"use client";

import React from "react";
import { appUrl } from "@/lib/site";
import { motion } from "framer-motion";
import { Check, ShieldCheck, ArrowRight, Sparkles, CreditCard } from "lucide-react";

const tiers = [
  {
    name: "Basic",
    tagline: "Four private conversations a month for steady, personal support.",
    price: "₦25,000",
    cadence: "per 30 days",
    featured: false,
    buttonText: "Choose Basic",
    features: [
      "4 one-to-one sessions with a licensed therapist",
      "Direct appointment scheduling",
      "Encrypted private reflection journal",
      "Personal safety plan",
      "Mood tracking and PHQ-9 / GAD-7 check-ins",
    ],
  },
  {
    name: "Pro",
    tagline: "Eight private conversations a month for deeper, ongoing guidance.",
    price: "₦45,000",
    cadence: "per 30 days",
    featured: true,
    badge: "Most popular",
    buttonText: "Choose Pro",
    features: [
      "8 one-to-one sessions (twice a week)",
      "Priority clinician matching",
      "Secure chat and video calls with your therapist",
      "Encrypted private reflection journal",
      "Personal safety plan with check-ins",
    ],
  },
  {
    name: "Max",
    tagline: "Twelve private conversations a month for comprehensive, intensive care.",
    price: "₦65,000",
    cadence: "per 30 days",
    featured: false,
    buttonText: "Choose Max",
    features: [
      "12 one-to-one sessions",
      "Flexible, comprehensive scheduling",
      "A dedicated lead clinician",
      "Secure chat and video calls with your therapist",
      "Full personal care toolkit",
    ],
  },
];

export default function Pricing() {
  return (
    <section id="pricing" className="py-24 bg-warm-sand/25 relative">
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
            <span>Subscription-Based Care</span>
          </motion.div>

          <motion.h2
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.08 }}
            className="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-deep-teal tracking-tight mb-6"
          >
            Clear, ethical membership. No surprise invoices.
          </motion.h2>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-50px" }}
            transition={{ duration: 0.4, delay: 0.16 }}
            className="text-lg text-deep-teal/80 leading-relaxed font-normal mb-8"
          >
            Because we do not sell your personal health records to advertisers, subscriptions sustain our verified therapists and the secure infrastructure that protects your data.
          </motion.p>
        </div>

        {/* Pricing Cards Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-6xl mx-auto">
          {tiers.map((tier, index) => (
            <motion.div
              key={tier.name}
              initial={{ opacity: 0, y: 25 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, margin: "-60px" }}
              transition={{
                duration: 0.45,
                delay: index * 0.1,
                ease: [0.21, 0.47, 0.32, 0.98],
              }}
              whileHover={{ y: -4 }}
              className={`rounded-3xl p-8 sm:p-10 shadow-card hover:shadow-card-hover border ${
                tier.featured
                  ? "border-coeus-blue/60 bg-mist-green relative"
                  : "border-mist-blue/25 bg-primary-canvas"
              } transition-lift flex flex-col justify-between`}
            >
              <div>
                {/* Badge if featured */}
                {tier.badge && (
                  <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-primary-canvas text-deep-teal text-xs font-extrabold border border-coeus-blue mb-4">
                    <Sparkles className="w-3.5 h-3.5 text-coeus-blue" />
                    <span>{tier.badge}</span>
                  </div>
                )}

                <h3 className="text-2xl font-bold text-deep-teal tracking-tight mb-2">
                  {tier.name}
                </h3>
                <p className="text-sm text-deep-teal/75 leading-relaxed mb-6 font-normal min-h-[40px]">
                  {tier.tagline}
                </p>

                {/* Price Display */}
                <div className="flex items-baseline gap-2 mb-8 pb-6 border-b border-mist-blue/20">
                  <span className="text-4xl sm:text-5xl font-extrabold text-deep-teal tracking-tight">
                    {tier.price}
                  </span>
                  <span className="text-sm text-deep-teal/70 font-medium">
                    {tier.cadence}
                  </span>
                </div>

                {/* Checklist */}
                <ul className="space-y-3.5 mb-8">
                  {tier.features.map((f) => (
                    <li key={f} className="flex items-start gap-3 text-sm text-deep-teal/85">
                      <div className="w-5 h-5 rounded-full bg-primary-canvas border border-mist-blue/40 flex items-center justify-center shrink-0 mt-0.5">
                        <Check className="w-3.5 h-3.5 text-coeus-blue" />
                      </div>
                      <span>{f}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Action Button */}
              <div>
                <motion.a
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  href={appUrl("/signup")}
                  className={`w-full inline-flex items-center justify-center gap-2 py-3.5 px-6 rounded-2xl text-sm font-bold shadow-sm transition-tactile ${
                    tier.featured
                      ? "bg-coeus-blue text-white hover:brightness-105"
                      : "bg-primary-canvas border border-deep-teal/30 text-deep-teal hover:bg-mist-green"
                  }`}
                >
                  <CreditCard className="w-4 h-4" />
                  <span>{tier.buttonText}</span>
                  <ArrowRight className="w-4 h-4" />
                </motion.a>

                <p className="text-[11px] text-center text-deep-teal/60 mt-3">
                  Secure payment via Paystack or bank transfer. Each plan runs for 30 days.
                </p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
