"use client";

import React, { useState } from "react";
import Navbar from "@/components/Navbar";
import Hero from "@/components/Hero";
import HowItWorks from "@/components/HowItWorks";
import Features from "@/components/Features";
import CareModel from "@/components/CareModel";
import BookingSection from "@/components/BookingSection";
import PrivacyShield from "@/components/PrivacyShield";
import Pricing from "@/components/Pricing";
import Footer from "@/components/Footer";
import CrisisCareModal from "@/components/CrisisCareModal";

export default function Home() {
  const [crisisModalOpen, setCrisisModalOpen] = useState(false);

  return (
    <div className="relative min-h-screen bg-primary-canvas text-deep-teal flex flex-col selection:bg-mist-green selection:text-deep-teal">
      {/* Navigation Topbar */}
      <Navbar onOpenCrisisModal={() => setCrisisModalOpen(true)} />

      {/* Main Content Sections */}
      <main className="flex-1 w-full">
        {/* Hero Section with Cloaked-style floating layered cards */}
        <Hero onOpenCrisisModal={() => setCrisisModalOpen(true)} />

        {/* 3-Step Interactive Process */}
        <HowItWorks />

        {/* Bento Grid Feature Showcase */}
        <Features />

        {/* Clinical Care Model */}
        <CareModel />

        {/* Embedded Calendly Booking Section */}
        <BookingSection />

        {/* Privacy & Comparison */}
        <PrivacyShield />

        {/* Subscription Membership */}
        <Pricing />
      </main>

      {/* Footer with Calming Crisis Care Ribbon */}
      <Footer onOpenCrisisModal={() => setCrisisModalOpen(true)} />

      {/* Crisis & Care Modal — Rule 4 Strict Compliance */}
      <CrisisCareModal
        isOpen={crisisModalOpen}
        onClose={() => setCrisisModalOpen(false)}
      />
    </div>
  );
}
