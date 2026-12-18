import globals from 'globals';

export default [{
    files: ['assets/js/**/*.js'],
    ignores: ['**/*.min.js', '**/prism*.js', '**/glightbox*.js'],
    languageOptions: {
        ecmaVersion: 2020,
        sourceType: 'script',
        globals: {
            ...globals.browser,
            MBSecure: 'readonly',
            SITE_CONFIG: 'readonly',
            GLightbox: 'readonly',
            Prism: 'readonly'
        }
    },
    rules: {
        // Possible Errors
        'no-console': 'warn',
        'no-debugger': 'error',
        'no-dupe-keys': 'error',
        'no-duplicate-case': 'error',
        'no-empty': 'warn',
        'no-extra-semi': 'error',
        'no-unreachable': 'error',
        'valid-typeof': 'error',

        // Best Practices
        'curly': ['error', 'multi-line'],
        'eqeqeq': ['warn', 'smart'],
        'no-eval': 'error',
        'no-implied-eval': 'error',
        'no-unused-vars': ['warn', { 'vars': 'all', 'args': 'none' }],

        // Stylistic Issues
        'indent': ['warn', 'tab', { 'SwitchCase': 1 }],
        'quotes': ['warn', 'single', { 'avoidEscape': true }],
        'semi': ['error', 'always'],
        'comma-dangle': ['warn', 'never'],
        'no-trailing-spaces': 'warn',
        'space-before-blocks': 'warn'
    },
}];
