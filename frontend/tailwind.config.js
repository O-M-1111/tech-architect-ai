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
          primary:   '#8B5CF6',
          secondary: '#22D3EE',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        display: ['"Space Grotesk"', 'Inter', 'sans-serif'],
      },
      boxShadow: {
        glow: '0 0 24px rgba(139, 92, 246, 0.25)',
        'glow-cyan': '0 0 24px rgba(34, 211, 238, 0.2)',
        card: '0 8px 32px rgba(0,0,0,0.35)',
      },
    },
  },
  plugins: [],
};
