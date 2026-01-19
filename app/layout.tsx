import "./globals.css";

export const metadata = {
  title: "Agentic Shortform Kit",
  description: "Ready-to-post 20s startup hacks short video with captions and visual plan.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
