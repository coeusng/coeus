"use client";

import { appUrl } from "@/lib/site";
import React from "react";
import Link from "next/link";
import { HeartPulse, ShieldCheck, Lock, ArrowUpRight } from "lucide-react";

interface FooterProps {
  onOpenCrisisModal: () => void;
}

export default function Footer({ onOpenCrisisModal }: FooterProps) {
  return (
    <footer className="bg-primary-canvas border-t border-mist-blue/20 pt-16 pb-12 text-deep-teal">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Calming Crisis Care Notice Strip (Rule 4: Deep-teal on mist-green with calm-amber accent) */}
        <div className="p-6 rounded-3xl bg-mist-green border border-calm-amber/60 mb-16 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3 text-center md:text-left">
            <div className="w-10 h-10 rounded-xl bg-primary-canvas border border-calm-amber flex items-center justify-center shrink-0">
              <HeartPulse className="w-5 h-5 text-calm-amber" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-deep-teal">Immediate Crisis Resources (24/7)</h4>
              <p className="text-xs text-deep-teal/80">
                If you are in immediate danger or distress, call <strong>988</strong> or text <strong>HOME to 741741</strong>. Free, confidential, 24/7.
              </p>
            </div>
          </div>

          <button
            onClick={onOpenCrisisModal}
            className="px-5 py-2 rounded-xl bg-primary-canvas border border-calm-amber text-xs font-bold text-deep-teal hover:bg-primary-canvas/80 transition-tactile shrink-0"
          >
            Launch Grounding Protocol
          </button>
        </div>

        {/* Main Footer Links & Branding */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-12 pb-12 border-b border-mist-blue/20">
          {/* Logo & Bio */}
          <div className="md:col-span-5 flex flex-col items-start">
            <Link href="/" className="flex items-center gap-3 mb-4">
              <div className="w-9 h-9 rounded-xl bg-mist-green border border-mist-blue flex items-center justify-center">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
                  <circle cx="12" cy="12" r="9" stroke="#6E9FAE" strokeWidth="2" strokeDasharray="3 3" />
                  <path d="M8 12C8 9.79086 9.79086 8 12 8C14.2091 8 16 9.79086 16 12" stroke="#6E9FAE" strokeWidth="2" strokeLinecap="round" />
                  <circle cx="12" cy="12" r="2" fill="#3E7189" />
                </svg>
              </div>
              <span className="font-extrabold text-2xl tracking-tight text-deep-teal">
                COEUS
              </span>
            </Link>

            <p className="text-sm text-deep-teal/80 leading-relaxed max-w-sm mb-6 font-normal">
              A private, clinically grounded sanctuary for your mind. Your journal is encrypted and never shown to your therapist, so your healing stays yours.
            </p>

            <div className="flex items-center gap-2 text-xs font-bold text-deep-teal bg-warm-sand/60 px-3 py-1.5 rounded-xl border border-mist-blue/25">
              <ShieldCheck className="w-4 h-4 text-coeus-blue" />
              <span>Encrypted Journal • HTTPS Everywhere</span>
            </div>
          </div>

          {/* Nav Columns */}
          <div className="md:col-span-2">
            <h4 className="text-xs font-bold uppercase tracking-wider text-deep-teal/60 mb-4">
              Platform
            </h4>
            <ul className="space-y-2.5 text-sm font-semibold text-deep-teal/80">
              <li>
                <Link href="#features" className="hover:text-coeus-blue transition-colors">
                  Private Journal
                </Link>
              </li>
              <li>
                <Link href="#how-it-works" className="hover:text-coeus-blue transition-colors">
                  How It Works
                </Link>
              </li>
              <li>
                <Link href="#booking" className="hover:text-coeus-blue transition-colors">
                  Session Booking
                </Link>
              </li>
              <li>
                <Link href="#pricing" className="hover:text-coeus-blue transition-colors">
                  Membership Tiers
                </Link>
              </li>
            </ul>
          </div>

          <div className="md:col-span-2">
            <h4 className="text-xs font-bold uppercase tracking-wider text-deep-teal/60 mb-4">
              Clinical & Care
            </h4>
            <ul className="space-y-2.5 text-sm font-semibold text-deep-teal/80">
              <li>
                <a href={appUrl("/therapist/login/")} className="hover:text-coeus-blue transition-colors flex items-center gap-1">
                  <span>Therapist Portal</span>
                  <ArrowUpRight className="w-3 h-3 text-coeus-blue" />
                </a>
              </li>
              <li>
                <Link href="#care-model" className="hover:text-coeus-blue transition-colors">
                  Triage Standards
                </Link>
              </li>
              <li>
                <button onClick={onOpenCrisisModal} className="hover:text-coeus-blue transition-colors text-left">
                  Crisis Protocols
                </button>
              </li>
            </ul>
          </div>

          <div className="md:col-span-3">
            <h4 className="text-xs font-bold uppercase tracking-wider text-deep-teal/60 mb-4">
              Security & Dignity
            </h4>
            <ul className="space-y-2.5 text-sm font-semibold text-deep-teal/80">
              <li>
                <Link href="#security" className="hover:text-coeus-blue transition-colors">
                  How We Protect Your Data
                </Link>
              </li>
              <li>
                <span className="text-deep-teal/60 text-xs">
                  We never use ad pixels, tracking beacons, or telemetry that identifies your device.
                </span>
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom bar */}
        <div className="pt-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-deep-teal/60">
          <p>© {new Date().getFullYear()} COEUS Mental Health Infrastructure. All rights reserved.</p>
          <div className="flex items-center gap-6">
            <a href={appUrl("/")} className="hover:text-coeus-blue">
              Backend Gateway
            </a>
            <span>•</span>
            <a href={appUrl("/therapist/login/")} className="hover:text-coeus-blue">
              Clinical Triage Admin
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
}
