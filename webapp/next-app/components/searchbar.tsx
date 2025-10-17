"use client";
import { useState } from "react";
import { Search } from "lucide-react";
import { useSearch } from "./searchcontext";

const SEARCH_OPTIONS = [
  "^NDX",
  "^GSPC",
  "^DJI",
  "AAPL",
  "MSFT",
  "GOOGL",
  "TSLA",
  "AMZN",
];

export default function SearchBar() {
  const { setSymbol } = useSearch();
  const [query, setQuery] = useState("");
  const [focused, setFocused] = useState(false);

  const filteredOptions = SEARCH_OPTIONS.filter((option) =>
    option.toLowerCase().includes(query.toLowerCase())
  ).slice(0, 8);

  const handleSearch = (symbol: string) => {
    setQuery(symbol);
    setSymbol(symbol);
    setFocused(false);
  };

  return (
    <div className="relative w-full max-w-2xl">
      {/* Animated glow */}
      <div 
        className={`absolute -inset-0.5 bg-gradient-to-r from-cyan-500 via-purple-500 to-pink-500 rounded-2xl blur-sm transition-opacity duration-300 ${
          focused ? 'opacity-75' : 'opacity-0'
        }`}
      />
      
      {/* Search input */}
      <div className="relative">
        <div 
          className={`relative backdrop-blur-xl bg-white/90 dark:bg-slate-900/90 border transition-all duration-300 rounded-2xl ${
            focused 
              ? 'border-purple-400/50 shadow-xl' 
              : 'border-gray-200 dark:border-gray-800 shadow-lg'
          }`}
        >
          <div className="flex items-center px-5 py-3.5">
            <Search 
              size={22} 
              className={`transition-colors duration-300 ${
                focused ? 'text-purple-500' : 'text-gray-400'
              }`}
            />
            
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onFocus={() => setFocused(true)}
              onBlur={() => setTimeout(() => setFocused(false), 200)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && query.trim()) {
                  handleSearch(query.trim());
                  setFocused(false);
                }
              }}
              placeholder="Search..."
              className="flex-1 bg-transparent border-none outline-none text-gray-900 dark:text-white placeholder-gray-400 text-base px-4"
            />
          </div>

        </div>

        {/* Dropdown */}
        {focused && filteredOptions.length > 0 && (
          <div 
            className="absolute mt-3 w-full backdrop-blur-xl bg-white/90 dark:bg-slate-900/90 border border-gray-200 dark:border-gray-800 rounded-2xl shadow-2xl overflow-hidden"
          >
            <div className="p-1.5">
              {filteredOptions.map((option, idx) => (
                <div
                  key={option}
                  onMouseDown={() => handleSearch(option)}
                  className="group px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 hover:bg-gradient-to-r hover:from-purple-500/10 hover:via-pink-500/10 hover:to-cyan-500/10"
                  style={{
                    animationDelay: `${idx * 30}ms`,
                    animation: 'fadeIn 0.3s ease-out forwards',
                    opacity: 0
                  }}
                >
                  <div className="flex items-center justify-between">
                    <span className="text-gray-700 dark:text-gray-300 group-hover:text-gray-900 dark:group-hover:text-white transition-colors">
                      {option}
                    </span>
                    <div className="w-1 h-1 rounded-full bg-purple-500 opacity-0 group-hover:opacity-100 transition-opacity" />
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      <style jsx>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(-5px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
      `}</style>
    </div>
  );
}