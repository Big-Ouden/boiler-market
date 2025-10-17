"use client";

import { Button } from "@heroui/button";
import { Link } from "@heroui/link";

export default function LandingPage() {
  return (
    <div className="fixed inset-0 -mx-6 -my-6"> {/* Reset margins and use full viewport */}
      <section className="flex flex-col items-center justify-center min-h-screen w-full bg-gradient-to-br from-blue-950 via-black to-blue-950 text-center px-6">
        <h1 className="bg-gradient-to-tr from-blue-boiler-dark to-blue-boiler-light bg-clip-text text-transparent font-bold text-5xl md:text-6xl font-extrabold tracking-tight mb-4">
          Boilermarket
        </h1>

        <p className="text-lg md:text-xl text-gray-300 max-w-xl mb-8">
          Forget Bloomberg terminals, embrace The Boiler App.
        </p>

        <Link href="/">
          <Button
            color="primary"
            radius="lg"
            size="lg"
            className="px-8 py-6 text-lg font-semibold shadow-lg hover:scale-105 transition-transform"
          >
            Launch App
          </Button>
        </Link>

        <p className="text-sm text-gray-500 mt-10">
          © {new Date().getFullYear()} Boilermarket. All rights reserved.
        </p>
      </section>
    </div>
  );
}
