import { useState } from "react"

function App() {
  const [city, setCity] = useState("Bengaluru")
  const [monthlyBudget, setMonthlyBudget] = useState("")
  const [bedrooms, setBedrooms] = useState("2")
  const [maximumWorkplaceDistance, setMaximumWorkplaceDistance] = useState("")
  const [maximumHospitalDistance, setMaximumHospitalDistance] = useState("")

  const [furnishedRequired, setFurnishedRequired] = useState(false)
  const [parkingRequired, setParkingRequired] = useState(false)
  const [liftRequired, setLiftRequired] = useState(false)
  const [wheelchairAccessRequired, setWheelchairAccessRequired] = useState(false)

  const [results, setResults] = useState([])
  const [alternatives, setAlternatives] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  const [showLogin, setShowLogin] = useState(false)
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [loginError, setLoginError] = useState("")

  const [showAIAssistant, setShowAIAssistant] = useState(false)
  const [aiMessage, setAiMessage] = useState("")
  const [aiAnswer, setAiAnswer] = useState("")
  const [aiLoading, setAiLoading] = useState(false)
  const [aiError, setAiError] = useState("")

  const cleanAIText = (text) => {
    return text
      .replace(/\*\*/g, "")
      .replace(/###\s*/g, "")
      .replace(/##\s*/g, "")
      .replace(/#\s*/g, "")
      .replace(/^\s*-\s+/gm, "• ")
      .replace(/^\s*\*\s+/gm, "• ")
      .trim()
  }

  const handleSearch = async () => {
    setLoading(true)
    setError("")
    setResults([])
    setAlternatives([])

    try {
      const token = localStorage.getItem("access_token")

      if (!token) {
        throw new Error("Please login before searching for properties.")
      }

      if (!city.trim()) {
        throw new Error("Please enter a city.")
      }

      if (!monthlyBudget || Number(monthlyBudget) <= 0) {
        throw new Error("Please enter a valid monthly budget.")
      }

      if (!bedrooms || Number(bedrooms) < 1) {
        throw new Error("Please select at least 1 bedroom.")
      }

      const response = await fetch(
        "http://127.0.0.1:8005/api/v1/tenant/recommendations",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            city: city.trim(),
            monthly_budget: Number(monthlyBudget),
            bedrooms: Number(bedrooms),
            workplace_location: null,
            maximum_workplace_distance_km:
              maximumWorkplaceDistance === ""
                ? null
                : Number(maximumWorkplaceDistance),
            preferred_hospital: null,
            maximum_hospital_distance_km:
              maximumHospitalDistance === ""
                ? null
                : Number(maximumHospitalDistance),
            furnished_required: furnishedRequired,
            parking_required: parkingRequired,
            lift_required: liftRequired,
            wheelchair_access_required: wheelchairAccessRequired,
            budget_mandatory: true,
            bedrooms_mandatory: true,
            parking_mandatory: parkingRequired,
            lift_mandatory: liftRequired,
            furnished_mandatory: furnishedRequired,
            workplace_distance_mandatory: false,
            hospital_distance_mandatory: false,
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || "Unable to fetch properties.")
      }

      setResults(data.best_matches || [])
      setAlternatives(data.closest_alternatives || [])

      if (
        (!data.best_matches || data.best_matches.length === 0) &&
        (!data.closest_alternatives ||
          data.closest_alternatives.length === 0)
      ) {
        setError(
          "No suitable properties were found. Try changing one or more preferences."
        )
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleAIMessage = async () => {
    setAiError("")
    setAiAnswer("")

    if (!aiMessage.trim()) {
      setAiError("Please enter a property question or requirement.")
      return
    }

    setAiLoading(true)

    try {
      const response = await fetch(
        "http://127.0.0.1:8005/api/v1/tenant/ai-assistant",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            message: aiMessage,
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || "The AI assistant could not answer right now."
        )
      }

      setAiAnswer(
        cleanAIText(data.answer || "No answer was returned.")
      )
    } catch (err) {
      setAiError(err.message)
    } finally {
      setAiLoading(false)
    }
  }

  const handleLogin = async () => {
    setLoginError("")

    try {
      const response = await fetch(
        "http://127.0.0.1:8005/api/v1/users/login",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            email,
            password,
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || "Login failed.")
      }

      localStorage.setItem("access_token", data.access_token)

      setShowLogin(false)
      setLoginError("")
      setPassword("")
    } catch (err) {
      setLoginError(err.message)
    }
  }

  const optionCardStyle = {
    display: "flex",
    alignItems: "center",
    gap: "10px",
    padding: "12px 14px",
    border: "1px solid #dbe4f0",
    borderRadius: "12px",
    background: "#f8fafc",
    cursor: "pointer",
  }

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">
          <div className="logo">R</div>
          <span>Real Estate AI</span>
        </div>

        <nav>
          <a href="#search">Find Homes</a>
          <a href="#features">Features</a>
          <a href="#about">About</a>

          <button
            type="button"
            className="login-button"
            onClick={() => {
              setShowAIAssistant(true)
              setAiError("")
            }}
          >
            AI Assistant
          </button>

          <button
            className="login-button"
            onClick={() => setShowLogin(true)}
          >
            Login
          </button>
        </nav>
      </header>

      <main>
        <section className="hero">
          <div className="hero-content">
            <span className="eyebrow">
              Personalized property recommendations
            </span>

            <h1>
              Find a home that actually
              <span> fits your life.</span>
            </h1>

            <p>
              Choose your budget, bedrooms, location needs and
              important amenities. We will rank the properties
              that best match your preferences.
            </p>

            <div
              className="search-card"
              id="search"
              style={{
                display: "grid",
                gap: "18px",
              }}
            >
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns:
                    "repeat(auto-fit, minmax(180px, 1fr))",
                  gap: "14px",
                }}
              >
                <div className="field">
                  <label>City</label>
                  <input
                    type="text"
                    value={city}
                    placeholder="Bengaluru"
                    onChange={(event) =>
                      setCity(event.target.value)
                    }
                  />
                </div>

                <div className="field">
                  <label>Monthly budget</label>
                  <input
                    type="number"
                    min="1"
                    placeholder="30000"
                    value={monthlyBudget}
                    onChange={(event) =>
                      setMonthlyBudget(event.target.value)
                    }
                  />
                </div>

                <div className="field">
                  <label>Bedrooms</label>
                  <select
                    value={bedrooms}
                    onChange={(event) =>
                      setBedrooms(event.target.value)
                    }
                    style={{
                      width: "100%",
                      minHeight: "46px",
                      border: "1px solid #cbd5e1",
                      borderRadius: "10px",
                      padding: "0 12px",
                      fontFamily: "inherit",
                      background: "#ffffff",
                    }}
                  >
                    <option value="1">1 BHK</option>
                    <option value="2">2 BHK</option>
                    <option value="3">3 BHK</option>
                    <option value="4">4 BHK</option>
                    <option value="5">5 BHK</option>
                  </select>
                </div>
              </div>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns:
                    "repeat(auto-fit, minmax(210px, 1fr))",
                  gap: "14px",
                }}
              >
                <div className="field">
                  <label>
                    Maximum workplace distance (km)
                  </label>
                  <input
                    type="number"
                    min="0"
                    step="0.5"
                    placeholder="Optional"
                    value={maximumWorkplaceDistance}
                    onChange={(event) =>
                      setMaximumWorkplaceDistance(
                        event.target.value
                      )
                    }
                  />
                </div>

                <div className="field">
                  <label>
                    Maximum hospital distance (km)
                  </label>
                  <input
                    type="number"
                    min="0"
                    step="0.5"
                    placeholder="Optional"
                    value={maximumHospitalDistance}
                    onChange={(event) =>
                      setMaximumHospitalDistance(
                        event.target.value
                      )
                    }
                  />
                </div>
              </div>

              <div>
                <label
                  style={{
                    display: "block",
                    fontWeight: 700,
                    marginBottom: "10px",
                  }}
                >
                  Amenities and accessibility
                </label>

                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns:
                      "repeat(auto-fit, minmax(190px, 1fr))",
                    gap: "10px",
                  }}
                >
                  <label style={optionCardStyle}>
                    <input
                      type="checkbox"
                      checked={furnishedRequired}
                      onChange={(event) =>
                        setFurnishedRequired(
                          event.target.checked
                        )
                      }
                    />
                    Furnished
                  </label>

                  <label style={optionCardStyle}>
                    <input
                      type="checkbox"
                      checked={parkingRequired}
                      onChange={(event) =>
                        setParkingRequired(
                          event.target.checked
                        )
                      }
                    />
                    Parking
                  </label>

                  <label style={optionCardStyle}>
                    <input
                      type="checkbox"
                      checked={liftRequired}
                      onChange={(event) =>
                        setLiftRequired(
                          event.target.checked
                        )
                      }
                    />
                    Lift
                  </label>

                  <label style={optionCardStyle}>
                    <input
                      type="checkbox"
                      checked={wheelchairAccessRequired}
                      onChange={(event) =>
                        setWheelchairAccessRequired(
                          event.target.checked
                        )
                      }
                    />
                    Wheelchair access
                  </label>
                </div>
              </div>

              <button
                className="search-button"
                onClick={handleSearch}
                disabled={loading}
              >
                {loading
                  ? "Finding properties..."
                  : "Find Properties"}
              </button>
            </div>

            {error && (
              <p
                style={{
                  color: "#dc2626",
                  marginTop: "18px",
                  fontWeight: "600",
                }}
              >
                {error}
              </p>
            )}

            <div className="stats">
              <div>
                <strong>Smart</strong>
                <span>Ranked Matches</span>
              </div>
              <div>
                <strong>Fast</strong>
                <span>Property Search</span>
              </div>
              <div>
                <strong>Personal</strong>
                <span>Your Preferences</span>
              </div>
            </div>
          </div>

          <div className="hero-visual">
            <div className="property-card">
              <div className="property-image">
                <span>Smart Match</span>
              </div>

              <div className="property-details">
                <div className="match-score">
                  Personalized
                </div>

                <h3>Find Your Ideal Property</h3>

                <p>
                  Search by budget, location and amenities
                </p>

                <div className="property-meta">
                  <span>Budget</span>
                  <span>Location</span>
                  <span>Amenities</span>
                </div>
              </div>
            </div>
          </div>
        </section>

        {results.length > 0 && (
          <section className="features">
            <div className="section-heading">
              <span>Recommended Properties</span>
              <h2>Your best property matches</h2>
            </div>

            <div className="feature-grid">
              {results.map((property) => (
                <div
                  className="feature-card"
                  key={property.property_id}
                >
                  <div className="match-score">
                    {property.suitability_score}% Match
                  </div>

                  <h3>{property.property_name}</h3>

                  <p>
                    {property.property_type &&
                      `${property.property_type} • `}
                    {property.locality}, {property.city}
                  </p>

                  <div
                    className="property-meta"
                    style={{ marginTop: "18px" }}
                  >
                    <span>{property.bedrooms} Beds</span>
                    <span>{property.bathrooms} Baths</span>

                    {property.area_sqft && (
                      <span>{property.area_sqft} sq ft</span>
                    )}

                    {property.parking && <span>Parking</span>}
                    {property.lift && <span>Lift</span>}
                    {property.wheelchair_access && (
                      <span>Wheelchair Access</span>
                    )}
                  </div>

                  <div
                    className="property-price"
                    style={{ marginTop: "18px" }}
                  >
                    ₹
                    {Number(
                      property.monthly_rent
                    ).toLocaleString("en-IN")}
                    <span>{" "}/ month</span>
                  </div>

                  <p
                    style={{
                      marginTop: "15px",
                      fontWeight: "600",
                    }}
                  >
                    {property.recommendation_status}
                  </p>

                  {property.matched_requirements &&
                    property.matched_requirements.length > 0 && (
                      <div style={{ marginTop: "18px" }}>
                        <strong>Why it matches</strong>
                        <ul
                          style={{
                            marginTop: "8px",
                            paddingLeft: "20px",
                          }}
                        >
                          {property.matched_requirements
                            .slice(0, 3)
                            .map((item, index) => (
                              <li key={index}>{item}</li>
                            ))}
                        </ul>
                      </div>
                    )}
                </div>
              ))}
            </div>
          </section>
        )}

        {results.length === 0 &&
          alternatives.length > 0 && (
            <section className="features">
              <div className="section-heading">
                <span>Closest Alternatives</span>
                <h2>These homes almost match your needs</h2>
                <p
                  style={{
                    marginTop: "10px",
                    color: "#64748b",
                  }}
                >
                  We could not find an exact match, but
                  these properties come closest.
                </p>
              </div>

              <div className="feature-grid">
                {alternatives.map((property) => (
                  <div
                    className="feature-card"
                    key={property.property_id}
                  >
                    <div className="match-score">
                      {property.suitability_score}% Match
                    </div>

                    <h3>{property.property_name}</h3>

                    <p>
                      {property.property_type &&
                        `${property.property_type} • `}
                      {property.locality}, {property.city}
                    </p>

                    <div
                      className="property-meta"
                      style={{ marginTop: "18px" }}
                    >
                      <span>{property.bedrooms} Beds</span>
                      <span>{property.bathrooms} Baths</span>
                      {property.parking && <span>Parking</span>}
                      {property.lift && <span>Lift</span>}
                      {property.wheelchair_access && (
                        <span>Wheelchair Access</span>
                      )}
                    </div>

                    <div
                      className="property-price"
                      style={{ marginTop: "18px" }}
                    >
                      ₹
                      {Number(
                        property.monthly_rent
                      ).toLocaleString("en-IN")}
                      <span>{" "}/ month</span>
                    </div>

                    <p
                      style={{
                        marginTop: "15px",
                        fontWeight: "600",
                        color: "#b45309",
                      }}
                    >
                      Closest alternative
                    </p>

                    {property.rejection_reasons &&
                      property.rejection_reasons.length > 0 && (
                        <div style={{ marginTop: "18px" }}>
                          <strong>
                            Why it was not an exact match
                          </strong>
                          <ul
                            style={{
                              marginTop: "8px",
                              paddingLeft: "20px",
                            }}
                          >
                            {property.rejection_reasons
                              .slice(0, 3)
                              .map((reason, index) => (
                                <li key={index}>{reason}</li>
                              ))}
                          </ul>
                        </div>
                      )}

                    {property.suggested_changes &&
                      property.suggested_changes.length > 0 && (
                        <div style={{ marginTop: "18px" }}>
                          <strong>Possible compromise</strong>
                          <ul
                            style={{
                              marginTop: "8px",
                              paddingLeft: "20px",
                            }}
                          >
                            {property.suggested_changes
                              .slice(0, 2)
                              .map((change, index) => (
                                <li key={index}>{change}</li>
                              ))}
                          </ul>
                        </div>
                      )}
                  </div>
                ))}
              </div>
            </section>
          )}

        <section
          className="features"
          id="features"
        >
          <div className="section-heading">
            <span>Why Real Estate AI?</span>
            <h2>Property search built around you</h2>
          </div>

          <div className="feature-grid">
            <div className="feature-card">
              <div className="feature-icon">01</div>
              <h3>Smart Recommendations</h3>
              <p>
                Properties are ranked based on your actual
                requirements, not just generic filters.
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-icon">02</div>
              <h3>Explainable Matches</h3>
              <p>
                See why each property matches your needs
                and where compromises may be required.
              </p>
            </div>

            <div className="feature-card">
              <div className="feature-icon">03</div>
              <h3>AI Property Assistant</h3>
              <p>
                Use the separate AI Assistant when you want
                to describe your needs naturally or ask
                follow-up property questions.
              </p>
            </div>
          </div>
        </section>
      </main>

      {showAIAssistant && (
        <div
          style={{
            position: "fixed",
            inset: 0,
            background: "rgba(15, 23, 42, 0.58)",
            backdropFilter: "blur(8px)",
            display: "grid",
            placeItems: "center",
            zIndex: 1100,
            padding: "20px",
          }}
          onClick={() => setShowAIAssistant(false)}
        >
          <div
            style={{
              width: "min(720px, 100%)",
              maxHeight: "88vh",
              overflowY: "auto",
              background: "#ffffff",
              borderRadius: "24px",
              padding: "30px",
              boxShadow:
                "0 30px 90px rgba(15, 23, 42, 0.28)",
              position: "relative",
            }}
            onClick={(event) => event.stopPropagation()}
          >
            <button
              type="button"
              aria-label="Close AI assistant"
              onClick={() => setShowAIAssistant(false)}
              style={{
                position: "absolute",
                top: "16px",
                right: "18px",
                width: "38px",
                height: "38px",
                border: "none",
                borderRadius: "50%",
                background: "#f1f5f9",
                color: "#475569",
                fontSize: "24px",
                lineHeight: 1,
                cursor: "pointer",
              }}
            >
              ×
            </button>

            <div
              style={{
                width: "52px",
                height: "52px",
                borderRadius: "15px",
                display: "grid",
                placeItems: "center",
                background: "#2563eb",
                color: "white",
                fontWeight: 800,
                marginBottom: "20px",
              }}
            >
              AI
            </div>

            <h2
              style={{
                fontSize: "30px",
                letterSpacing: "-1px",
                marginBottom: "8px",
              }}
            >
              AI Property Assistant
            </h2>

            <p
              style={{
                color: "#64748b",
                lineHeight: 1.6,
                marginBottom: "22px",
              }}
            >
              Describe what you need in everyday language.
              You can ask about budget, BHK, locality,
              parking, lift, accessibility, furnishing and
              other property requirements.
            </p>

            <textarea
              value={aiMessage}
              onChange={(event) =>
                setAiMessage(event.target.value)
              }
              placeholder="Example: Find me a furnished 2BHK in Bengaluru under ₹30,000 with parking and lift"
              rows="4"
              style={{
                width: "100%",
                resize: "vertical",
                padding: "16px",
                borderRadius: "12px",
                border: "1px solid #cbd5e1",
                fontFamily: "inherit",
                fontSize: "15px",
                boxSizing: "border-box",
              }}
            />

            <button
              type="button"
              className="search-button"
              onClick={handleAIMessage}
              disabled={aiLoading}
              style={{
                width: "100%",
                marginTop: "14px",
              }}
            >
              {aiLoading
                ? "Finding the best answer..."
                : "Ask AI Assistant"}
            </button>

            {aiError && (
              <p
                style={{
                  color: "#b91c1c",
                  background: "#fef2f2",
                  border: "1px solid #fecaca",
                  borderRadius: "12px",
                  padding: "12px",
                  marginTop: "16px",
                  lineHeight: 1.5,
                }}
              >
                {aiError}
              </p>
            )}

            {aiAnswer && (
              <div
                style={{
                  marginTop: "20px",
                  padding: "20px",
                  borderRadius: "16px",
                  background: "#f8fafc",
                  border: "1px solid #e2e8f0",
                }}
              >
                <strong
                  style={{
                    display: "block",
                    marginBottom: "12px",
                    fontSize: "18px",
                  }}
                >
                  Property suggestions
                </strong>

                <div
                  style={{
                    whiteSpace: "pre-wrap",
                    lineHeight: 1.8,
                    color: "#334155",
                  }}
                >
                  {aiAnswer}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {showLogin && (
        <div
          className="login-overlay"
          style={{
            position: "fixed",
            inset: 0,
            background: "rgba(15, 23, 42, 0.55)",
            backdropFilter: "blur(8px)",
            display: "grid",
            placeItems: "center",
            zIndex: 1000,
            padding: "20px",
          }}
          onClick={() => setShowLogin(false)}
        >
          <div
            className="login-modal"
            style={{
              width: "min(420px, 100%)",
              background: "#ffffff",
              borderRadius: "24px",
              padding: "34px",
              boxShadow:
                "0 30px 90px rgba(15, 23, 42, 0.28)",
              position: "relative",
            }}
            onClick={(event) => event.stopPropagation()}
          >
            <button
              type="button"
              aria-label="Close login"
              onClick={() => {
                setShowLogin(false)
                setLoginError("")
              }}
              style={{
                position: "absolute",
                top: "16px",
                right: "18px",
                width: "38px",
                height: "38px",
                border: "none",
                borderRadius: "50%",
                background: "#f1f5f9",
                color: "#475569",
                fontSize: "24px",
                lineHeight: 1,
                cursor: "pointer",
              }}
            >
              ×
            </button>

            <div
              style={{
                width: "48px",
                height: "48px",
                borderRadius: "14px",
                display: "grid",
                placeItems: "center",
                background: "#2563eb",
                color: "white",
                fontWeight: 800,
                fontSize: "20px",
                marginBottom: "22px",
              }}
            >
              R
            </div>

            <h2
              style={{
                fontSize: "30px",
                letterSpacing: "-1px",
                marginBottom: "8px",
              }}
            >
              Welcome back
            </h2>

            <p
              style={{
                color: "#64748b",
                lineHeight: 1.6,
                marginBottom: "26px",
              }}
            >
              Login to continue your personalized
              property search.
            </p>

            <div
              style={{
                display: "grid",
                gap: "16px",
              }}
            >
              <div className="field">
                <label>Email</label>
                <input
                  type="email"
                  placeholder="you@example.com"
                  value={email}
                  onChange={(event) =>
                    setEmail(event.target.value)
                  }
                />
              </div>

              <div className="field">
                <label>Password</label>
                <input
                  type="password"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(event) =>
                    setPassword(event.target.value)
                  }
                />
              </div>

              <button
                type="button"
                className="search-button"
                style={{
                  width: "100%",
                  marginTop: "4px",
                }}
                onClick={handleLogin}
              >
                Login
              </button>
            </div>

            {loginError && (
              <p
                style={{
                  color: "#b45309",
                  background: "#fffbeb",
                  border: "1px solid #fde68a",
                  borderRadius: "10px",
                  padding: "11px 12px",
                  marginTop: "16px",
                  fontSize: "13px",
                  lineHeight: 1.5,
                }}
              >
                {loginError}
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default App