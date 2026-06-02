import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{js,ts,jsx,tsx}", "./components/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#08111f",
        panel: "#101c2e",
        line: "#24344f",
        signal: "#28d7a0",
        warn: "#f59e0b",
        danger: "#ef4444",
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(40, 215, 160, 0.22), 0 18px 60px rgba(12, 25, 45, 0.48)",
      },
    },
  },
  plugins: [],
};

export default config;
