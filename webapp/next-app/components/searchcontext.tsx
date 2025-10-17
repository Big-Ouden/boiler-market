"use client";
import { createContext, useContext, useState, ReactNode } from "react";

type SearchContextType = {
  symbol: string;
  setSymbol: (symbol: string) => void;
};

const SearchContext = createContext<SearchContextType | undefined>(undefined);

export function SearchProvider({ children }: { children: ReactNode }) {
  const [symbol, setSymbol] = useState("^NDX");

  return (
    <SearchContext.Provider value={{ symbol, setSymbol }}>
      {children}
    </SearchContext.Provider>
  );
}

export function useSearch() {
  const context = useContext(SearchContext);
  if (context === undefined) {
    throw new Error("useSearch must be used within a SearchProvider");
  }
  return context;
}