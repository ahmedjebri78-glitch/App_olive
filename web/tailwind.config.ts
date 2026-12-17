import type { Config } from "tailwindcss";
import animate from "tailwindcss-animate";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    container: { center: true, padding: "1rem" },
    extend: {
      colors: {
        background: "#F7F8F3",
        foreground: "#243128",
        border: "#DDE4D7",
        input: "#D3DBCD",
        ring: "#6D984B",
        primary: { DEFAULT: "#315C3B", foreground: "#FFFFFF", hover: "#284D31" },
        secondary: { DEFAULT: "#6D984B", foreground: "#FFFFFF" },
        leaf: { DEFAULT: "#EAF2E5", foreground: "#315C3B" },
        accent: { DEFAULT: "#EAF2E5", foreground: "#315C3B" },
        muted: { DEFAULT: "#EFF2EB", foreground: "#5E6B61" },
        card: { DEFAULT: "#FFFFFF", foreground: "#243128" },
        warning: { DEFAULT: "#E5A52B", foreground: "#243128", soft: "#FBF1DC" },
        critical: { DEFAULT: "#D9534F", foreground: "#FFFFFF", soft: "#FBE7E6" },
        destructive: { DEFAULT: "#D9534F", foreground: "#FFFFFF" },
      },
      borderRadius: {
        lg: "0.875rem",
        md: "0.625rem",
        sm: "0.375rem",
        xl: "1.125rem",
      },
      boxShadow: {
        card: "0 1px 2px rgba(36,49,40,0.04), 0 4px 16px rgba(36,49,40,0.06)",
      },
      fontFamily: {
        sans: [
          "system-ui",
          "-apple-system",
          "Segoe UI",
          "Roboto",
          "Noto Sans Arabic",
          "Tahoma",
          "Arial",
          "sans-serif",
        ],
      },
    },
  },
  plugins: [animate],
};

export default config;
