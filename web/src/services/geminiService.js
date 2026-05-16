import { GoogleGenAI, Type } from "@google/genai";

function getApiKey() {
  // Vite only exposes env vars prefixed with VITE_ to the browser.
  return import.meta.env.VITE_GEMINI_API_KEY;
}

function getClient() {
  const apiKey = getApiKey();
  if (!apiKey) {
    throw new Error("VITE_GEMINI_API_KEY is missing");
  }
  return new GoogleGenAI({ apiKey });
}

function normalizeTokens(text) {
  return String(text || "")
    .toLowerCase()
    .split(/[^a-z0-9+#.]+/g)
    .filter(Boolean);
}

function uniqueStrings(values) {
  const out = [];
  const seen = new Set();
  for (const v of Array.isArray(values) ? values : []) {
    const s = String(v || "").trim();
    const key = s.toLowerCase();
    if (!s || seen.has(key)) continue;
    seen.add(key);
    out.push(s);
  }
  return out;
}

function computeLocalMatchAnalysis(job, profile) {
  const profileSkills = uniqueStrings(profile?.skills);
  const jobSkills = uniqueStrings(job?.requirements || job?.skills);

  const pSet = new Set(profileSkills.map((s) => s.toLowerCase()));
  const jSet = new Set(jobSkills.map((s) => s.toLowerCase()));

  const overlap = [];
  for (const s of jSet) {
    if (pSet.has(s)) overlap.push(s);
  }

  const unionSize = new Set([...pSet, ...jSet]).size;
  const skillJaccard = unionSize ? overlap.length / unionSize : 0;

  const titleTokens = new Set(normalizeTokens(job?.title));
  const roleTokens = new Set(normalizeTokens(profile?.role));
  let titleHitCount = 0;
  for (const t of titleTokens) {
    if (roleTokens.has(t) && t.length > 2) titleHitCount += 1;
  }
  const titleScore = titleTokens.size ? titleHitCount / titleTokens.size : 0;

  let matchScore = typeof job?.matchScore === 'number' ? job.matchScore : null;
  if (matchScore === null || Number.isNaN(matchScore)) {
    // Heuristic score if we don't already have one.
    const blended = 0.7 * skillJaccard + 0.3 * titleScore;
    matchScore = Math.round(100 * blended);
    if (matchScore < 25 && overlap.length >= 2) matchScore = 45;
    if (matchScore === 0) matchScore = overlap.length ? 40 : 30;
  }
  matchScore = Math.max(0, Math.min(100, Math.round(matchScore)));

  const topOverlap = overlap
    .slice(0, 6)
    .map((s) => jobSkills.find((orig) => orig.toLowerCase() === s) || s);
  const missing = jobSkills
    .filter((s) => !pSet.has(s.toLowerCase()))
    .slice(0, 6);

  const roleLine = profile?.role ? `Role alignment with: ${profile.role}.` : "";
  const overlapLine = topOverlap.length
    ? `Top overlapping skills: ${topOverlap.join(", ")}.`
    : "No strong skill overlap detected from the listed requirements.";
  const missingLine = missing.length
    ? `Potential gaps to strengthen: ${missing.join(", ")}.`
    : "";

  const matchReason = [roleLine, overlapLine, missingLine].filter(Boolean).join(" ");
  return { matchScore, matchReason };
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
  const apiKey = getApiKey();
  if (!apiKey) {
    console.warn("VITE_GEMINI_API_KEY not set; using local match analysis.");
    return computeLocalMatchAnalysis(job, profile);
  }

  try {
    const ai = getClient();
    const response = await ai.models.generateContent({
      model: "gemini-1.5-flash",
      contents: `Analyze the match between this job candidate and the job description.
      
      CANDIDATE PROFILE:
      - Role: ${profile?.role || ""}
      - Skills: ${(profile?.skills || []).join(", ")}
      - Experience: ${profile?.experience || ""}
      
      JOB DESCRIPTION:
      - Title: ${job?.title || ""}
      - Company: ${job?.company || ""}
      - Requirements: ${((job?.requirements || job?.skills) || []).join(", ")}
      - Full Description: ${job?.description || ""}
      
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

    const parsed = JSON.parse(response.text);
    if (
      parsed &&
      typeof parsed.matchScore === "number" &&
      typeof parsed.matchReason === "string" &&
      parsed.matchReason.trim()
    ) {
      return parsed;
    }
  } catch (e) {
    console.warn("Gemini match analysis failed; using local analysis.", e);
  }

  return computeLocalMatchAnalysis(job, profile);
}
