import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Data Science Skill Gap Analysis & Mastery Tracker",
  description: "Identify your data science skill gaps with our AI-powered assessment tool. Track your progress across Python, Machine Learning, and Data Analysis skills to prepare for high-stakes interviews.",
  keywords: [
    "data science skill gap analysis",
    "data science skill assessment platform",
    "master data science skills",
    "AI powered knowledge tracing",
    "data science interview preparation online",
    "machine learning career path",
    "python data science practice"
  ],
};

export default function SkillGraphLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <>{children}</>;
}
