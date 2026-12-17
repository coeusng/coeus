"use client";

import { appUrl } from "@/lib/site";
import React, { useState } from "react";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import { ShieldCheck, HeartPulse, Menu, X, ArrowRight, Lock } from "lucide-react";

interface NavbarProps {
  onOpenCrisisModal: () => void;
}

export default function Navbar({ onOpenCrisisModal }: NavbarProps) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 w-full bg-primary-canvas/85 backdrop-blur-md border-b border-mist-blue/20 transition-all duration-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-20">
          {/* Logo with strict mist-blue lines and geometric privacy mark */}
          <Link href="/" className="flex items-center gap-3 group">
            <div className="w-10 h-10 rounded-xl bg-mist-green border border-mist-blue flex items-center justify-center transition-transform group-hover:scale-105">
              <svg
                width="24"
                height="24"
                viewBox="0 0 24 24"
                fill="none"
                xmlns="http://www.w3.org/2000/svg"
                className="text-mist-blue"
              >
                <circle cx="12" cy="12" r="9" stroke="#6E9FAE" strokeWidth="2" strokeDasharray="3 3" />
                <path d="M8 12C8 9.79086 9.79086 8 12 8C14.2091 8 16 9.79086 16 12C16 14.2091 14.2091 16 12 16" stroke="#6E9FAE" strokeWidth="2" strokeLinecap="round" />
                <circle cx="12" cy="12" r="2.5" fill="#3E7189" />
              </svg>
            </div>
            <div className="flex flex-col">
              <span className="font-extrabold text-2xl tracking-tight text-deep-teal leading-none">
                COEUS
              </span>
              <span className="text-[10px] uppercase tracking-widest text-deep-teal/60 font-semibold mt-0.5">
                Private Care
              </span>
            </div>
          </Link>

          {/* Desktop Navigation Links */}
          <nav className="hidden md:flex items-center gap-8">
            <Link
              href="#features"
              className="text-sm font-semibold text-deep-teal/80 hover:text-coeus-blue transition-colors"
            >
              Features
            </Link>
            <Link
              href="#how-it-works"
              className="text-sm font-semibold text-deep-teal/80 hover:text-coeus-blue transition-colors"
            >
              How It Works
            </Link>
            <Link
              href="#care-model"
              className="text-sm font-semibold text-deep-teal/80 hover:text-coeus-blue transition-colors"
            >
              Clinical Care
            </Link>
            <Link
              href="#security"
              className="text-sm font-semibold text-deep-teal/80 hover:text-coeus-blue transition-colors"
            >
              Privacy
            </Link>
            <Link
              href="#pricing"
              className="text-sm font-semibold text-deep-teal/80 hover:text-coeus-blue transition-colors"
            >
              Membership
            </Link>
          </nav>

          {/* Right Action Buttons */}
          <div className="hidden md:flex items-center gap-4">
            {/* Crisis Care Quick Trigger — Deep-teal on mist-green with calm-amber accent */}
            <button
              onClick={onOpenCrisisModal}
              className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-semibold bg-mist-green text-deep-teal border border-calm-amber/70 hover:border-calm-amber transition-all shadow-subtle hover:scale-[1.02]"
              title="Immediate Crisis Support Protocol"
            >
              <HeartPulse className="w-3.5 h-3.5 text-calm-amber" />
              <span>24/7 Care Access</span>
            </button>

            {/* Sign In link */}
            <a
              href={appUrl("/signin")}
              className="text-sm font-semibold text-deep-teal hover:text-coeus-blue px-3 py-2 transition-colors"
            >
              Sign In
            </a>

            {/* Primary CTA in coeus-blue with tactile brightness shift */}
            <motion.a
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              href="#booking"
              className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl bg-coeus-blue text-white text-sm font-bold shadow-sm hover:brightness-105 transition-tactile"
            >
              <span>Book a Session</span>
              <ArrowRight className="w-4 h-4" />
            </motion.a>
          </div>

          {/* Mobile Menu Button */}
          <div className="flex md:hidden items-center gap-2">
            <button
              onClick={onOpenCrisisModal}
              className="p-2 rounded-lg bg-mist-green text-deep-teal border border-calm-amber/60"
              aria-label="24/7 Care"
            >
              <HeartPulse className="w-4 h-4 text-calm-amber" />
            </button>
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 rounded-lg text-deep-teal hover:bg-mist-green transition-colors"
              aria-label="Toggle menu"
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu Drawer */}
      <AnimatePresence>
        {mobileMenuOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.25, ease: "easeInOut" }}
            className="md:hidden border-t border-mist-blue/20 bg-primary-canvas px-6 py-6 space-y-4 shadow-floating"
          >
            <nav className="flex flex-col space-y-3">
              <Link
                href="#features"
                onClick={() => setMobileMenuOpen(false)}
                className="text-base font-semibold text-deep-teal hover:text-coeus-blue"
              >
                Features
              </Link>
              <Link
                href="#how-it-works"
                onClick={() => setMobileMenuOpen(false)}
                className="text-base font-semibold text-deep-teal hover:text-coeus-blue"
              >
                How It Works
              </Link>
              <Link
                href="#care-model"
                onClick={() => setMobileMenuOpen(false)}
                className="text-base font-semibold text-deep-teal hover:text-coeus-blue"
              >
                Clinical Care
              </Link>
              <Link
                href="#security"
                onClick={() => setMobileMenuOpen(false)}
                className="text-base font-semibold text-deep-teal hover:text-coeus-blue"
              >
                Privacy
              </Link>
              <Link
                href="#pricing"
                onClick={() => setMobileMenuOpen(false)}
                className="text-base font-semibold text-deep-teal hover:text-coeus-blue"
              >
                Membership
              </Link>
            </nav>

            <div className="pt-4 border-t border-mist-blue/20 flex flex-col gap-3">
              <button
                onClick={() => {
                  setMobileMenuOpen(false);
                  onOpenCrisisModal();
                }}
                className="w-full flex items-center justify-center gap-2 py-3 rounded-xl bg-mist-green text-deep-teal font-semibold border border-calm-amber"
              >
                <HeartPulse className="w-4 h-4 text-calm-amber" />
                <span>24/7 Immediate Crisis Protocol</span>
              </button>

              <a
                href={appUrl("/signin")}
                className="w-full py-3 rounded-xl border border-deep-teal/20 text-center font-semibold text-deep-teal hover:bg-mist-green"
              >
                Sign In
              </a>

              <a
                href="#booking"
                onClick={() => setMobileMenuOpen(false)}
                className="w-full py-3 rounded-xl bg-coeus-blue text-white text-center font-bold hover:brightness-105"
              >
                Book a Session
              </a>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}
