import React, { useState } from 'react';

interface LogoButtonProps {
  src: string;               
  alt: string;              
  onClick?: () => void;      
  size?: number;
  toggled : boolean;
}

export const LogoButton: React.FC<LogoButtonProps> = ({
  src,
  alt,
  onClick,
  size = 32, 

}) => {
   const [toggled, setToggled] = useState(true);

  const handleClick = () => {
    setToggled((prev) => !prev);
    onClick?.();
  };

  return (
    <button
      onClick={handleClick}
      className={`p-2 rounded-lg transition-colors ${
        toggled ? 'hover:bg-gray-500 bg-gray-600' : 'hover:bg-gray-700'
      }`}
      aria-label={alt} 
    >
      <img
        src={src}
        alt={alt}
        className="object-contain"
        style={{ width: size, height: size }}
      />
    </button>
  );
};