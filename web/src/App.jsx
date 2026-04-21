import React, { useMemo, useRef, useState } from 'react'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000')
  .toString()
  .replace(/\/$/, '')

function uniq(items) {
  return Array.from(new Set(items))
}

function toSkillsList(text) {
  return uniq(
    text
      .split(/[\n,]+/)
      .map((s) => s.trim())
      .filter(Boolean)
  )
}

async function fetchJson(url, options) {
  const res = await fetch(url, options)
  const raw = await res.text()
  const data = raw ? JSON.parse(raw) : null

  if (!res.ok) {
    const detail = data?.detail ?? res.statusText
    const message = typeof detail === 'string' ? detail : JSON.stringify(detail)
    throw new Error(message)
  }

  return data
}

function formatPercent01(value) {
  const num = Number(value)
  if (!Number.isFinite(num)) return '—'
  const pct = Math.round(Math.max(0, Math.min(1, num)) * 100)
  return `${pct}%`
}

function companyInitials(name) {
  const cleaned = (name || '').trim()
  if (!cleaned) return '?'
  const parts = cleaned.split(/\s+/).filter(Boolean)
  const first = parts[0]?.[0] ?? ''
  const second = parts[1]?.[0] ?? parts[0]?.[1] ?? ''
  return (first + second).toUpperCase()
}

function formatTimeLabel(date) {
  if (!date) return '—'
  try {
    const d = date instanceof Date ? date : new Date(date)
    return d.toLocaleString(undefined, {
      weekday: 'short',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch {
    return '—'
  }
}

export default function App() {
  const fileInputRef = useRef(null)
  const [isDragActive, setIsDragActive] = useState(false)

  const [file, setFile] = useState(null)
  const [parseMessage, setParseMessage] = useState('')

  const [cvUpdatedLabel, setCvUpdatedLabel] = useState('2 Hours Ago')
  const [matchGeneratedAt, setMatchGeneratedAt] = useState(null)

  const [titlePreference, setTitlePreference] = useState('')
  const [location, setLocation] = useState('')
  const [skillsText, setSkillsText] = useState('')

  const [recommendMessage, setRecommendMessage] = useState('')
  const [results, setResults] = useState(null)

  const profile = useMemo(
    () => ({
      skills: toSkillsList(skillsText),
      location: location.trim(),
      title_preference: titlePreference.trim()
    }),
    [skillsText, location, titlePreference]
  )

  function handlePickFile(nextFile) {
    setFile(nextFile)
    setParseMessage('')
    setRecommendMessage('')
    setResults(null)

    if (nextFile) {
      setCvUpdatedLabel('Just now')
      void handleUploadCv(nextFile)
    }
  }

  function handleDrop(e) {
    e.preventDefault()
    e.stopPropagation()
    setIsDragActive(false)

    const nextFile = e.dataTransfer?.files?.[0] ?? null
    if (nextFile) {
      handlePickFile(nextFile)
    }
  }

  function handleDragOver(e) {
    e.preventDefault()
    e.stopPropagation()
    setIsDragActive(true)
  }

  function handleDragLeave(e) {
    e.preventDefault()
    e.stopPropagation()
    setIsDragActive(false)
  }

  async function handleUploadCv(nextFile = file) {
    if (!nextFile) {
      fileInputRef.current?.click()
      return
    }

    setParseMessage('Uploading…')
    setRecommendMessage('')
    setResults(null)

    const form = new FormData()
    form.append('file', nextFile)

    try {
      const parsed = await fetchJson(`${API_BASE_URL}/api/v1/resume/parse`, {
        method: 'POST',
        body: form
      })

      setSkillsText((parsed.skills || []).join('\n'))
      setLocation(parsed.location || '')
      setTitlePreference(parsed.title_preference || '')
      setCvUpdatedLabel('Just now')
      setParseMessage('CV processed')

      try {
        setRecommendMessage('Matching…')
        const rec = await fetchJson(`${API_BASE_URL}/api/v1/recommend`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(parsed)
        })

        setResults(rec)
        setMatchGeneratedAt(new Date())
        setRecommendMessage('')
      } catch (e) {
        setRecommendMessage(`Error: ${e.message}`)
      }
    } catch (e) {
      setParseMessage(`Error: ${e.message}`)
      setRecommendMessage('')
    }
  }

  const demoMatches = [
    {
      score: 0.94,
      title: 'Lead Senior Product Designer',
      company: 'InnoTech Solutions',
      location: 'San Francisco, CA',
      when: 'Today, 10:30 AM'
    },
    {
      score: 0.89,
      title: 'Product Design Systems Lead',
      company: 'Aurora Labs',
      location: 'Remote',
      when: 'Today, 08:12 AM'
    },
    {
      score: 0.86,
      title: 'UX Strategy Manager',
      company: 'NeonWorks',
      location: 'New York, NY',
      when: 'Yesterday, 06:05 PM'
    }
  ]

  const matchRows = results?.jobs?.length
    ? results.jobs.slice(0, 10).map((j) => ({
        score: j.score,
        title: j.title,
        company: j.company,
        location: j.location,
        when: matchGeneratedAt ? formatTimeLabel(matchGeneratedAt) : 'Today'
      }))
    : demoMatches

  return (
    <div className="page">
      <header className="topbar">
        <div className="container topbarInner">
          <div className="brand" aria-label="MatchPro">
            <div className="logo" aria-hidden="true" />
            <div>
              <div className="brandTitle">MatchPro</div>
              <div className="brandMeta">Job matching • career workspace</div>
            </div>
          </div>

          <nav className="menu" aria-label="Primary">
            <a className="menuLink" href="#jobs">
              Find Jobs
            </a>
            <a className="menuLink" href="#companies">
              Companies
            </a>
            <a className="menuLink" href="#resources">
              Resources
            </a>
            <button type="button" className="uploadCta" onClick={handleUploadCv}>
              Upload CV
            </button>
            <div className="userProfile" aria-label="User profile">
              <div className="userAvatar" aria-hidden="true">
                AC
              </div>
              <div className="userMeta">
                <div className="userName">Alex Carter</div>
                <div className="userSub">User Profile</div>
              </div>
              <div className="userCaret" aria-hidden="true">
                ▾
              </div>
            </div>
          </nav>
        </div>
      </header>

      <main className="container workspace">
        <div className="workspaceHeader">
          <h1 className="workspaceTitle">My Career Workspace</h1>
          <p className="workspaceSubtitle">
            A unified view of your CV, matches, and activity—designed for premium focus.
          </p>
        </div>

        <section className="dashboard" aria-label="Career workspace dashboard">
          <aside className="panel panelProfile" id="cv" aria-label="My Profile and CV">
            <div className="panelHeader">
              <h2 className="panelTitle">My Profile &amp; CV</h2>
            </div>

            <div className="profileCard">
              <div className="profileTop">
                <div className="avatar" aria-hidden="true">
                  AC
                </div>
                <div>
                  <div className="profileName">Alex Carter</div>
                  <div className="profileRole">Senior Product Designer</div>
                </div>
              </div>

              <div className="cvRow">
                <div className="docIcon" aria-hidden="true" />
                <div className="cvMeta">
                  <div className="cvFilename">{file ? file.name : 'Alex_Carter_CV_v3.pdf'}</div>
                  <div className="cvUpdated">Last Updated: {cvUpdatedLabel}</div>
                </div>
                <button
                  type="button"
                  className="updateCv"
                  onClick={() => fileInputRef.current?.click()}
                >
                  Update CV
                </button>
              </div>

              <div
                className={isDragActive ? 'dropzone dropzoneActive' : 'dropzone'}
                onDragOver={handleDragOver}
                onDragEnter={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                role="button"
                tabIndex={0}
                onClick={() => fileInputRef.current?.click()}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') fileInputRef.current?.click()
                }}
                aria-label="Resume upload dropzone"
              >
                <input
                  ref={fileInputRef}
                  className="fileInput"
                  type="file"
                  accept=".pdf,.docx,.txt"
                  onChange={(e) => handlePickFile(e.target.files?.[0] ?? null)}
                />
                <div className="dropzoneInner">
                  <div className="dropTitle">Drag &amp; drop your resume</div>
                  <div className="dropMeta">PDF, DOCX, or TXT • up to 10 MB</div>
                  {file ? (
                    <div className="fileChip" title={file.name}>
                      Ready to upload
                    </div>
                  ) : (
                    <div className="dropHint">or click to browse files</div>
                  )}
                </div>
              </div>

              {parseMessage ? <p role="status" className="status">{parseMessage}</p> : null}
              {recommendMessage ? <p role="status" className="status">{recommendMessage}</p> : null}

              {profile.skills.length ? (
                <div className="skills">
                  <div className="skillsTitle">Extracted Skills</div>
                  <div className="skillsGrid">
                    {profile.skills.slice(0, 24).map((s) => (
                      <span key={s} className="tag">
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              ) : null}
            </div>
          </aside>

          <section className="panel panelMatches" id="jobs" aria-label="Matched jobs">
            <div className="panelHeader">
              <h2 className="panelTitle">Matched Jobs</h2>
              <span className="pill">{results?.total ?? matchRows.length}</span>
            </div>

            <div className="matchesWrap">
              <table className="matchesTable">
                <thead>
                  <tr>
                    <th>Match %</th>
                    <th>Job Title</th>
                    <th>Company</th>
                    <th>Location</th>
                    <th>Match Date</th>
                  </tr>
                </thead>
                <tbody>
                  {matchRows.map((row, idx) => (
                    <tr key={`${row.title}-${idx}`} className="matchRow">
                      <td>
                        <span className="matchScore">{formatPercent01(row.score)}</span>
                      </td>
                      <td>
                        <div className="jobTitle">{row.title}</div>
                      </td>
                      <td>
                        <div className="companyCell">
                          <span className="companyLogo" aria-hidden="true">
                            {companyInitials(row.company)}
                          </span>
                          <span className="companyName">{row.company}</span>
                        </div>
                      </td>
                      <td>{row.location}</td>
                      <td className="matchDate">{row.when}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <aside className="panel panelInfo" id="resources" aria-label="Related info">
            <div className="panelHeader">
              <h2 className="panelTitle">Related Info</h2>
            </div>

            <div className="stats">
              <div className="stat">
                <div className="statLabel">New Matches (24h)</div>
                <div className="statValue">{results?.jobs?.length ? Math.min(results.jobs.length, 5) : 5}</div>
              </div>
              <div className="stat">
                <div className="statLabel">Applications Sent</div>
                <div className="statValue">18</div>
              </div>
              <div className="stat">
                <div className="statLabel">Interviews Scheduled</div>
                <div className="statValue">3</div>
              </div>
            </div>

            <div className="activity">
              <div className="activityTitle">Recent Activity</div>
              <ul className="activityList">
                <li>InnoTech Solutions viewed your CV</li>
                <li>Aurora Labs saved your profile</li>
                <li>New role matches were generated</li>
              </ul>
            </div>
          </aside>
        </section>
      </main>
    </div>
  )
}
