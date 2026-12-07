import nextVitals from 'eslint-config-next/core-web-vitals';

export default [
  {ignores: ['.next/**', 'node_modules/**']},
  ...nextVitals,
  {
    // Keep the existing Hooks lint policy while adopting Next's flat config.
    rules: {
      'react-hooks/refs': 'off',
      'react-hooks/set-state-in-effect': 'off',
    },
  },
];
