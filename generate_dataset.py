import pandas as pd
import numpy as np
import pickle

# List of 50 programming languages
languages = [
    "Python", "JavaScript", "Java", "C++", "C#", "Ruby", "PHP", "Swift", "Go", "Kotlin",
    "TypeScript", "Rust", "SQL", "R", "Shell", "MATLAB", "Dart", "Objective-C", "Lua", "Shell Scripting",
    "Scala", "Groovy", "Haskell", "Perl", "F#", "Elixir", "Groovy", "Visual Basic", "Fortran", "Julia",
    "VHDL", "Assembly", "Forth", "ActionScript", "Apex", "Tcl", "Ada", "Vala", "Xojo", "Crystal",
    "Clojure", "F#", "OCaml"
]

# Randomly generated scores for features (scaled from 1-10 for simplicity)
np.random.seed(0)

usage = np.random.uniform(1, 30, len(languages))  # Usage in percentage
job_demand = np.random.randint(6, 11, len(languages))  # Job demand score (1-10)
learning_resources = np.random.randint(6, 11, len(languages))  # Learning resources score (1-10)
developer_satisfaction = np.random.randint(5, 10, len(languages))  # Developer satisfaction score (1-10)
community_activity = np.random.randint(5, 10, len(languages))  # Community activity score (1-10)

# Create a DataFrame from the generated data
df = pd.DataFrame({
    "Programming Language": languages,
    "Usage (%)": usage,
    "Job Demand (1-10)": job_demand,
    "Learning Resources (1-10)": learning_resources,
    "Developer Satisfaction (1-10)": developer_satisfaction,
    "Community Activity (1-10)": community_activity
})

# Calculate a score for each language based on the weighted sum of factors
weights = {
    "Usage (%)": 0.4,
    "Job Demand (1-10)": 0.3,
    "Learning Resources (1-10)": 0.1,
    "Developer Satisfaction (1-10)": 0.1,
    "Community Activity (1-10)": 0.1
}

# Apply the weighted sum
df["Rank Score"] = (df["Usage (%)"] * weights["Usage (%)"] +
                    df["Job Demand (1-10)"] * weights["Job Demand (1-10)"] +
                    df["Learning Resources (1-10)"] * weights["Learning Resources (1-10)"] +
                    df["Developer Satisfaction (1-10)"] * weights["Developer Satisfaction (1-10)"] +
                    df["Community Activity (1-10)"] * weights["Community Activity (1-10)"])

# Rank the languages based on the calculated score
df["Rank"] = df["Rank Score"].rank(ascending=False, method="min")

# Save the dataset as a .pkl file
with open("programming_languages_ranking.pkl", "wb") as f:
    pickle.dump(df, f)

print("Dataset created and saved to 'programming_languages_ranking.pkl'")
