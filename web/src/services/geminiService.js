import { GoogleGenAI, Type } from "@google/genai";

function getClient() {
  const apiKey = process.env.GEMINI_API_KEY || import.meta.env.VITE_GEMINI_API_KEY;
  if (!apiKey) {
    throw new Error("GEMINI_API_KEY is missing");
  }
  return new GoogleGenAI({ apiKey });
}

export async function parseCV(cvText) {
  const ai = getClient();
  const response = await ai.models.generateContent({
    model: "gemini-1.5-flash",
    contents: `Extract the following information from this CV text:
    1. Name
    2. Primary Role
    3. List of key skills
    4. Years of experience (summary)
    5. A short professional bio
    
    TEXT: ${cvText}`,
    config: {
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          name: { type: Type.STRING },
          role: { type: Type.STRING },
          skills: { type: Type.ARRAY, items: { type: Type.STRING } },
          experience: { type: Type.STRING },
          bio: { type: Type.STRING },
        },
        required: ["name", "role", "skills", "experience", "bio"],
      },
    },
  });

  return JSON.parse(response.text);
}

export async function getMatchAnalysis(job, profile) {
  const ai = getClient();
  const response = await ai.models.generateContent({
    model: "gemini-1.5-flash",
    contents: `Analyze the match between this job candidate and the job description.
    
    CANDIDATE PROFILE:
    - Role: ${profile.role}
    - Skills: ${profile.skills.join(", ")}
    - Experience: ${profile.experience}
    
    JOB DESCRIPTION:
    - Title: ${job.title}
    - Company: ${job.company}
    - Requirements: ${job.requirements.join(", ")}
    - Full Description: ${job.description}
    
    Provide a match score (0-100) and a brief "Why this job?" explanation.`,
    config: {
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          matchScore: { type: Type.NUMBER },
          matchReason: { type: Type.STRING },
        },
        required: ["matchScore", "matchReason"],
      },
    },
  });

  return JSON.parse(response.text);
}
