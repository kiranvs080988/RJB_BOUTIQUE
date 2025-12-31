const Logo = ({ className = "w-12 h-12" }: { className?: string }) => {
  return (
    <img src="/logo.png" alt="Logo" className={`${className} animate-pulse`} />
  );
};

export default Logo;
