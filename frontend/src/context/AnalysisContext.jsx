import { createContext, useState } from "react";

export const AnalysisContext = createContext(null);

export function AnalysisProvider({ children }) {
  const [selectedRole, setSelectedRole] = useState(null);
  const [customRoleTitle, setCustomRoleTitle] = useState("");
  const [jobDescriptionText, setJobDescriptionText] = useState("");
  const [currentAnalysis, setCurrentAnalysis] = useState(null);
  const [latestResume, setLatestResume] = useState(null);

  return (
    <AnalysisContext.Provider
      value={{
        selectedRole,
        setSelectedRole,
        customRoleTitle,
        setCustomRoleTitle,
        jobDescriptionText,
        setJobDescriptionText,
        currentAnalysis,
        setCurrentAnalysis,
        latestResume,
        setLatestResume,
      }}
    >
      {children}
    </AnalysisContext.Provider>
  );
}
