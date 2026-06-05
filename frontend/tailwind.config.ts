import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        solar: {
          DEFAULT: "#F97316",
          dark: "#EA580C",
          light: "#FB923C",
        },
        navy: {
          DEFAULT: "#1E3A5F",
          dark: "#152A45",
        },
        ink: "#1A1A2E",
        surface: "#F8FAFC",
      },
    },
  },
  plugins: [],
};

export default config;
