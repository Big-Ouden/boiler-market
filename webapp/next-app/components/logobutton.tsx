interface LogoButtonProps {
  src: string;               
  alt: string;              
  onClick?: () => void;      
  size?: number;            
}

export const LogoButton: React.FC<LogoButtonProps> = ({
  src,
  alt,
  onClick,
  size = 32, 
}) => {
  return (
    <button
      onClick={onClick}
      className="p-2 rounded-lg hover:bg-gray-200 transition-colors"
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