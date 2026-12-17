"use client";

import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { HeartPulse, PhoneCall, MessageSquare, Wind, X, ShieldCheck, CheckCircle2 } from "lucide-react";

interface CrisisCareModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export default function CrisisCareModal({ isOpen, onClose }: CrisisCareModalProps) {
  const [breathingPhase, setBreathingPhase] = useState<"Inhale" | "Hold" | "Exhale">("Inhale");
  const [seconds, setSeconds] = useState(4);

  // Gentle 4-4-4 box breathing pacing
  useEffect(() => {
    if (!isOpen) return;
    const interval = setInterval(() => {
      setSeconds((prev) => {
        if (prev <= 1) {
          setBreathingPhase((phase) => {
            if (phase === "Inhale") return "Hold";
            if (phase === "Hold") return "Exhale";
            return "Inhale";
          });
          return 4;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(interval);
  }, [isOpen]);

  if (!isOpen) return null;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 overflow-y-auto">
        {/* Soft backdrop */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          className="fixed inset-0 bg-deep-teal/40 backdrop-blur-sm"
        />

        {/* Modal Window: Strictly Deep-Teal text on Mist-Green background, accented with Calm-Amber. NO ALARM RED. */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 15 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 15 }}
          transition={{ duration: 0.28, ease: [0.21, 0.47, 0.32, 0.98] }}
          className="relative w-full max-w-2xl rounded-3xl bg-mist-green border-2 border-calm-amber p-6 sm:p-10 shadow-floating text-deep-teal z-10 my-8"
        >
          {/* Close button */}
          <button
            onClick={onClose}
            className="absolute top-6 right-6 p-2 rounded-full bg-primary-canvas/80 text-deep-teal hover:bg-primary-canvas transition-colors border border-calm-amber/30"
            aria-label="Close crisis support"
          >
            <X className="w-5 h-5 text-deep-teal" />
          </button>

          {/* Header Badge */}
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-primary-canvas text-deep-teal border border-calm-amber text-xs font-bold tracking-wide mb-4">
            <HeartPulse className="w-4 h-4 text-calm-amber" />
            <span>24/7 De-escalation & Care Sanctuary</span>
          </div>

          <h2 className="text-2xl sm:text-3xl font-extrabold text-deep-teal tracking-tight mb-2">
            You are safe. We are here right beside you.
          </h2>
          <p className="text-base text-deep-teal/85 leading-relaxed mb-6 font-normal">
            Take a slow breath. If you are experiencing overwhelming distress or thoughts of harm, you do not have to carry it alone. These confidential resources are completely free, verified, and available immediately.
          </p>

          {/* Interactive Gentle Breathing Guide */}
          <div className="mb-8 p-5 rounded-2xl bg-primary-canvas border border-mist-blue/30 flex flex-col sm:flex-row items-center gap-6">
            <div className="relative w-24 h-24 flex items-center justify-center">
              <motion.div
                animate={{
                  scale: breathingPhase === "Inhale" ? [1, 1.3] : breathingPhase === "Hold" ? 1.3 : [1.3, 1],
                  borderColor: breathingPhase === "Hold" ? "#E0A44A" : "#3E7189",
                }}
                transition={{ duration: 4, ease: "easeInOut" }}
                className="w-20 h-20 rounded-full border-4 border-coeus-blue/60 flex items-center justify-center bg-mist-green/40"
              />
              <div className="absolute text-center">
                <span className="block text-xs font-semibold text-deep-teal/70 uppercase tracking-wider">
                  {breathingPhase}
                </span>
                <span className="text-lg font-extrabold text-deep-teal">{seconds}s</span>
              </div>
            </div>
            <div className="flex-1 text-center sm:text-left">
              <h4 className="font-bold text-deep-teal text-base mb-1 flex items-center justify-center sm:justify-start gap-1.5">
                <Wind className="w-4 h-4 text-coeus-blue" />
                <span>Box Breathing Exercise</span>
              </h4>
              <p className="text-sm text-deep-teal/80 leading-relaxed">
                Follow the gentle circle. Inhale peace, hold gently, and exhale tension. You are grounded in this exact moment.
              </p>
            </div>
          </div>

          {/* Immediate Contact Care Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
            {/* 988 Suicide & Crisis Lifeline */}
            <a
              href="tel:988"
              className="flex items-start gap-3 p-4 rounded-2xl bg-primary-canvas border border-mist-blue/30 hover:border-calm-amber hover:shadow-card transition-all group"
            >
              <div className="w-10 h-10 rounded-xl bg-mist-green flex items-center justify-center shrink-0 border border-calm-amber/40">
                <PhoneCall className="w-5 h-5 text-deep-teal" />
              </div>
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-calm-amber block">
                  Free • 24/7 • Confidential
                </span>
                <h3 className="font-bold text-deep-teal text-base group-hover:text-coeus-blue transition-colors">
                  Call or Text 988
                </h3>
                <p className="text-xs text-deep-teal/80 mt-1">
                  National Suicide & Crisis Lifeline. Immediate connection with a compassionate counselor.
                </p>
              </div>
            </a>

            {/* Crisis Text Line */}
            <a
              href="sms:741741?body=HOME"
              className="flex items-start gap-3 p-4 rounded-2xl bg-primary-canvas border border-mist-blue/30 hover:border-calm-amber hover:shadow-card transition-all group"
            >
              <div className="w-10 h-10 rounded-xl bg-mist-green flex items-center justify-center shrink-0 border border-calm-amber/40">
                <MessageSquare className="w-5 h-5 text-deep-teal" />
              </div>
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-calm-amber block">
                  SMS Support
                </span>
                <h3 className="font-bold text-deep-teal text-base group-hover:text-coeus-blue transition-colors">
                  Text HOME to 741741
                </h3>
                <p className="text-xs text-deep-teal/80 mt-1">
                  Crisis Text Line. Free 24/7 crisis counseling over text message without speaking aloud.
                </p>
              </div>
            </a>
          </div>

          {/* COEUS On-Call Clinical Guarantee */}
          <div className="p-4 rounded-2xl bg-primary-canvas/70 border border-mist-blue/30 flex items-center gap-3">
            <ShieldCheck className="w-6 h-6 text-coeus-blue shrink-0" />
            <p className="text-xs text-deep-teal/85 leading-relaxed">
              <strong className="text-deep-teal font-semibold">COEUS Clinical Priority:</strong> If you are an active subscriber, our clinical triage lead will expedite urgent appointment scheduling within 2 hours.
            </p>
          </div>

          {/* Bottom Action */}
          <div className="mt-6 flex flex-col sm:flex-row items-center justify-between gap-3 pt-4 border-t border-mist-blue/20">
            <span className="text-xs text-deep-teal/70">
              International resources? Contact local emergency services (112 / 999).
            </span>
            <button
              onClick={onClose}
              className="w-full sm:w-auto px-6 py-2.5 rounded-xl bg-deep-teal text-white font-semibold text-sm hover:brightness-110 transition-tactile"
            >
              I am grounded now
            </button>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
