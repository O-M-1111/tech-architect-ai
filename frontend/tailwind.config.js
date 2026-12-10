/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        'bg-base':     'rgb(var(--c-bg-base) / <alpha-value>)',
        'bg-surface':  'rgb(var(--c-bg-surface) / <alpha-value>)',
        'bg-elevated': 'rgb(var(--c-bg-elevated) / <alpha-value>)',
        'fg-primary':  'rgb(var(--c-fg-primary) / <alpha-value>)',
        'fg-muted':    'rgb(var(--c-fg-muted) / <alpha-value>)',
        accent: {
          primary:   '#5E6AD2',
          secondary: '#22D3EE',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        display: ['"Space Grotesk"', 'Inter', 'sans-serif'],
      },
      boxShadow: {
        glow: '0 0 0 1px rgb(94 106 210 / 0.30), 0 2px 12px rgb(94 106 210 / 0.12)',
        'glow-cyan': '0 0 0 1px rgb(34 211 238 / 0.25)',
        card: '0 4px 24px rgba(0,0,0,0.25)',
      },
    },
  },
  plugins: [],
};
