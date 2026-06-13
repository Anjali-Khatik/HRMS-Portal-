// app/layout.tsx
import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css"; // or your global styles file
import SessionSwitcher from "@/components/SessionSwitcher"; // Import the component

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "HR Copilot Portal",
  description: "AI-Powered HRMS Platform",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>
        {/* Render the switcher at the very top of the webpage */}
        <SessionSwitcher /> 
        
        {/* Your regular page layouts render here */}
        <main>{children}</main> 
      </body>
    </html>
  );
}