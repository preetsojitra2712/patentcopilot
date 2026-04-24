import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "#0B0D12",
        panel: "#121622",
        panelAlt: "#171C2A",
        border: "#2A3143",
        muted: "#9BA7BD",
      },
    },
  },
  plugins: [],
};

export default config;
