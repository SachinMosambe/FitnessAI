"use client";

import { motion } from "framer-motion";
import Link from "next/link";

import { Button } from "@/components/ui/button";

export default function HomePage() {
  return (
    <section className="flex min-h-[70vh] flex-col justify-center gap-8">
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="space-y-4"
      >
        <p className="font-display text-5xl tracking-tight text-foreground md:text-7xl">
          VitalOS
        </p>
        <h1 className="max-w-2xl text-2xl font-medium text-foreground/90 md:text-3xl">
          Your personal health and fitness operating system.
        </h1>
        <p className="max-w-xl text-lg text-muted-foreground">
          Adaptive workouts, nutrition, and AI coaching grounded in evidence — available
          around the clock.
        </p>
        <div className="flex flex-wrap gap-3 pt-2">
          <Button asChild size="lg">
            <Link href="/register">Get started</Link>
          </Button>
          <Button asChild variant="outline" size="lg">
            <Link href="/login">Sign in</Link>
          </Button>
        </div>
      </motion.div>
    </section>
  );
}
