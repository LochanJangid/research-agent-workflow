import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Reasearch Agent WorkFlow",
  description: "Reasearch Agent WorkFlow",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
