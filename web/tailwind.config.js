/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                'v42-deep': '#050505',
                'v42-purple': '#6d28d9',
                'v42-blue': '#3b82f6',
            }
        },
    },
    plugins: [],
}
