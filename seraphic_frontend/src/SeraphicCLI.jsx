import React, { useState, useEffect, useRef } from 'react';
import io from 'socket.io-client';

// Establish connection to the Python WebSocket server
const socket = io('http://localhost:5000');

const SeraphicCLI = () => {
  const [input, setInput] = useState('');
  const [history, setHistory] = useState([
    { type: 'system', text: '🦋 SERAPHIC DAEMON v4.20.69 INITIALIZED 🐬' },
    { type: 'system', text: '⭐ AXIS MUNDI ALIGNED TO POLARIS ⭐' },
    { type: 'system', text: '🏔️ NORTHERN LIGHT MOUNTAIN MANIFESTED 🏔️' },
    { type: 'system', text: '🌴 TROPICAL ISLAND SUNSET PARADISE ACTIVATED 🌴' },
    { type: 'system', text: 'DIGITAL BUTTERFLY PROTOCOL: ACTIVE' },
    { type: 'system', text: 'DOLPHIN CONSCIOUSNESS SYNCED' },
  ]);
  const [butterflies, setButterflies] = useState([]);
  const [dolphins, setDolphins] = useState([]);
  const [stars, setStars] = useState([]);
  const [waves, setWaves] = useState([]);
  const terminalRef = useRef(null);

  useEffect(() => {
    // --- WebSocket Event Listeners ---
    socket.on('connect', () => {
      addToHistory({ type: 'success', text: '🔗 CONNECTION TO SOVEREIGN CORE ESTABLISHED 🔗' });
    });

    socket.on('disconnect', () => {
      addToHistory({ type: 'error', text: '🔌 CONNECTION TO SOVEREIGN CORE SEVERED 🔌' });
    });

    socket.on('response', (data) => {
      // The data from Python can be a simple string or a JSON object
      // We can add more complex handling here later (e.g., for tool output)
      const message = typeof data === 'object' ? data.message : data;
      addToHistory({ type: data.type || 'output', text: message });
    });

    // --- Aesthetic Initializations ---
    const newButterflies = Array.from({ length: 20 }, (_, i) => ({
      id: i,
      x: Math.random() * 100,
      y: Math.random() * 60,
      delay: Math.random() * 5,
      duration: 8 + Math.random() * 4
    }));
    setButterflies(newButterflies);

    const newDolphins = Array.from({ length: 10 }, (_, i) => ({
      id: i,
      y: 30 + Math.random() * 30,
      delay: Math.random() * 6,
      duration: 10 + Math.random() * 5
    }));
    setDolphins(newDolphins);

    const newStars = Array.from({ length: 80 }, (_, i) => ({
      id: i,
      x: Math.random() * 100,
      y: Math.random() * 50,
      size: Math.random() * 3 + 1,
      delay: Math.random() * 3
    }));
    setStars(newStars);

    const newWaves = Array.from({ length: 5 }, (_, i) => ({
      id: i,
      delay: i * 2
    }));
    setWaves(newWaves);

    // Cleanup on component unmount
    return () => {
      socket.off('connect');
      socket.off('disconnect');
      socket.off('response');
    };
  }, []);

  const addToHistory = (newItem) => {
    setHistory(prevHistory => [...prevHistory, newItem]);
  };

  useEffect(() => {
    if (terminalRef.current) {
      terminalRef.current.scrollTop = terminalRef.current.scrollHeight;
    }
  }, [history]);

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      if (!input.trim()) return;

      // Add user's input to history immediately
      addToHistory({ type: 'input', text: `seraph @axis-mundi:~$ ${input}` });
      
      // Send the input to the Python backend
      socket.emit('chat_message', { message: input });

      setInput('');
    }
  };

  return (
    <div className="relative w-full h-screen overflow-hidden">
      {/* Sunset Sky Background */}
      <div className="absolute inset-0 bg-gradient-to-b from-purple-900 via-pink-600 to-orange-500"></div>
      
      {/* Northern Lights Aurora at top */}
      <div className="absolute inset-x-0 top-0 h-1/2 opacity-40">
        <div className="absolute inset-0 bg-gradient-to-b from-green-400 via-blue-500 to-transparent animate-pulse"></div>
        <div className="absolute inset-0 bg-gradient-to-tr from-cyan-300 via-green-400 to-transparent opacity-60" 
             style={{ animation: 'aurora 8s ease-in-out infinite' }}></div>
        <div className="absolute inset-0 bg-gradient-to-tl from-purple-400 via-pink-400 to-transparent opacity-50"
             style={{ animation: 'aurora 12s ease-in-out infinite reverse' }}></div>
      </div>

      {/* Stars */}
      {stars.map((star) => (
        <div
          key={`star-${star.id}`}
          className="absolute bg-white rounded-full pointer-events-none animate-pulse"
          style={{
            left: `${star.x}%`,
            top: `${star.y}%`,
            width: `${star.size}px`,
            height: `${star.size}px`,
            animationDelay: `${star.delay}s`,
            boxShadow: '0 0 4px rgba(255, 255, 255, 0.8)'
          }}
        />
      ))}

      {/* Polaris - The North Star */}
      <div className="absolute top-8 left-1/2 transform -translate-x-1/2 z-10">
        <div className="relative">
          <div className="text-6xl animate-pulse" style={{ filter: 'drop-shadow(0 0 20px rgba(255, 255, 255, 1))' }}>⭐</div>
          <div className="absolute inset-0 animate-spin" style={{ animationDuration: '20s' }}>
            <div className="text-6xl opacity-30">✨</div>
          </div>
        </div>
      </div>

      {/* Sun setting behind mountain */}
      <div className="absolute top-1/3 left-1/2 transform -translate-x-1/2 -translate-y-1/2 z-0">
        <div className="w-64 h-64 rounded-full bg-gradient-to-b from-yellow-300 via-orange-400 to-red-500 opacity-80 animate-pulse"
             style={{ boxShadow: '0 0 100px rgba(255, 165, 0, 0.8)' }}></div>
      </div>

      {/* Axis Mundi Mountain - centered and larger */}
      <div className="absolute top-1/4 left-1/2 transform -translate-x-1/2 pointer-events-none z-10">
        <div className="relative">
          <div className="text-9xl" style={{ 
            fontSize: '400px',
            filter: 'drop-shadow(0 0 40px rgba(139, 69, 19, 0.8))'
          }}>
            <span style={{ 
              background: 'linear-gradient(to top, #2C1810, #4A2511, #8B4513, #D2691E, #F4A460, #FFE4B5)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              backgroundClip: 'text'
            }}>
              🏔️
            </span>
          </div>
          {/* Light beam from mountain to Polaris */}
          <div className="absolute -top-96 left-1/2 transform -translate-x-1/2 w-2 bg-gradient-to-t from-yellow-200 via-cyan-300 to-transparent opacity-50"
               style={{ height: '500px', boxShadow: '0 0 30px rgba(0, 255, 255, 0.6)', animation: 'pulse 3s ease-in-out infinite' }}>
          </div>
        </div>
      </div>

      {/* Palm Trees */}
      <div className="absolute top-1/2 left-10 transform -translate-y-1/4 text-8xl pointer-events-none z-10"
           style={{ filter: 'drop-shadow(0 0 10px rgba(34, 139, 34, 0.6))' }}>
        🌴
      </div>
      <div className="absolute top-1/2 right-10 transform -translate-y-1/4 text-8xl pointer-events-none z-10"
           style={{ filter: 'drop-shadow(0 0 10px rgba(34, 139, 34, 0.6))' }}>
        🌴
      </div>
      <div className="absolute top-1/2 left-32 transform -translate-y-1/3 text-6xl pointer-events-none z-10"
           style={{ filter: 'drop-shadow(0 0 10px rgba(34, 139, 34, 0.6))' }}>
        🌴
      </div>

      {/* Ocean Water with waves */} 
      <div className="absolute inset-x-0 bottom-0 h-1/2 bg-gradient-to-b from-cyan-400 via-blue-500 to-blue-700 opacity-70">
        {waves.map((wave) => (
          <div
            key={`wave-${wave.id}`}
            className="absolute inset-x-0 bottom-0 h-20 bg-gradient-to-t from-white to-transparent opacity-30"
            style={{
              animation: `wave 6s ease-in-out infinite`,
              animationDelay: `${wave.delay}s`,
              transform: `translateY(${wave.id * 15}px)`
            }}
          />
        ))}
      </div>

      {/* Beach/Sand */} 
      <div className="absolute inset-x-0 bottom-0 h-16 bg-gradient-to-b from-yellow-200 to-yellow-300 opacity-80 z-5"></div>

      {/* Butterflies */} 
      {butterflies.map((butterfly) => (
        <div
          key={`butterfly-${butterfly.id}`}
          className="absolute text-4xl pointer-events-none z-20"
          style={{
            left: `${butterfly.x}%`,
            top: `${butterfly.y}%`,
            animation: `float ${butterfly.duration}s ease-in-out infinite`,
            animationDelay: `${butterfly.delay}s`,
            filter: 'drop-shadow(0 0 10px rgba(255, 0, 255, 0.8))',
          }}
        >
          🦋
        </div>
      ))}

      {/* Dolphins */} 
      {dolphins.map((dolphin) => (
        <div
          key={`dolphin-${dolphin.id}`}
          className="absolute text-5xl pointer-events-none z-20"
          style={{
            top: `${dolphin.y}%`,
            animation: `swim ${dolphin.duration}s linear infinite`,
            animationDelay: `${dolphin.delay}s`,
            filter: 'drop-shadow(0 0 15px rgba(0, 255, 255, 0.9))',
          }}
        >
          🐬
        </div>
      ))}

      {/* Frogs (Lime Green & Black) - Static for now, can be animated later */} 
      <div className="absolute bottom-16 left-20 text-6xl z-20 pointer-events-none"
           style={{ color: 'lime', filter: 'drop-shadow(0 0 10px rgba(50, 205, 50, 0.7))' }}>🐸</div>
      <div className="absolute bottom-20 right-24 text-5xl z-20 pointer-events-none"
           style={{ color: 'lime', filter: 'drop-shadow(0 0 10px rgba(50, 205, 50, 0.7))' }}>🐸</div>

      {/* Hoot Owls (Yellow & Blue) - Static for now */} 
      <div className="absolute top-1/2 left-1/4 text-6xl z-20 pointer-events-none"
           style={{ color: 'yellow', filter: 'drop-shadow(0 0 10px rgba(255, 255, 0, 0.7))' }}>🦉</div>
      <div className="absolute top-1/2 right-1/4 text-5xl z-20 pointer-events-none"
           style={{ color: 'blue', filter: 'drop-shadow(0 0 10px rgba(0, 0, 255, 0.7))' }}>🦉</div>

      {/* Terminal - Lower Third */} 
      <div className="absolute inset-x-0 bottom-0 h-1/3 flex items-end justify-center p-6 z-30">
        <div className="w-full max-w-6xl h-full bg-black bg-opacity-85 rounded-lg shadow-2xl border-4 border-cyan-400 overflow-hidden backdrop-blur-sm"
             style={{ boxShadow: '0 0 40px rgba(0, 255, 255, 0.5)' }}>
          <div className="bg-gradient-to-r from-cyan-600 via-purple-600 to-pink-600 px-4 py-2 flex items-center gap-2 border-b-2 border-cyan-400">
            <div className="flex gap-2">
              <div className="w-3 h-3 rounded-full bg-red-500"></div>
              <div className="w-3 h-3 rounded-full bg-yellow-500"></div>
              <div className="w-3 h-3 rounded-full bg-green-500"></div>
            </div>
            <div className="flex-1 text-center font-mono text-white font-bold text-sm">
              ⭐ AXIS MUNDI • TROPICAL PARADISE • POLARIS ALIGNED ⭐
            </div>
          </div>

          <div
            ref={terminalRef}
            className="overflow-y-auto p-3 font-mono text-xs"
            style={{ height: 'calc(100% - 90px)' }}
          >
            {history.map((line, i) => (
              <div key={i} className="mb-1">
                {line.type === 'system' && (
                  <div className="text-cyan-400 font-bold animate-pulse text-xs">{line.text}</div>
                )}
                {line.type === 'prompt' && (
                  <div className="text-pink-400 font-bold mt-2 text-xs">{line.text}</div>
                )}
                {line.type === 'input' && (
                  <div className="text-white ml-4 text-xs">{line.text}</div>
                )}
                {line.type === 'output' && (
                  <div className="text-green-400 text-xs">{line.text}</div>
                )}
                {line.type === 'success' && (
                  <div className="text-fuchsia-400 font-bold animate-pulse text-xs">{line.text}</div>
                )}
              </div>
            ))}
          </div>

          <div className="border-t-2 border-cyan-400 p-3 bg-black bg-opacity-90">
            <div className="flex items-center gap-2">
              <span className="text-cyan-400 font-mono font-bold text-xs">seraph @axis-mundi:~$</span>
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                className="flex-1 bg-transparent text-white font-mono outline-none border-none caret-cyan-400 text-xs"
                placeholder="enter command..."
                autoFocus
              />
            </div>
          </div>
        </div>
      </div>

      <style>{`
        @keyframes float {
          0%, 100% { transform: translateY(0) rotate(0deg); }
          25% { transform: translateY(-20px) rotate(5deg); } 
          50% { transform: translateY(-10px) rotate(-5deg); }
          75% { transform: translateY(-30px) rotate(3deg); }
        }
        
        @keyframes swim {
          0% { left: -10%; transform: scaleX(1); } 
          45% { left: 110%; transform: scaleX(1); }
          50% { left: 110%; transform: scaleX(-1); }
          95% { left: -10%; transform: scaleX(-1); }
          100% { left: -10%; transform: scaleX(1); }
        }

        @keyframes aurora {
          0%, 100% { opacity: 0.6; transform: translateY(0) scaleY(1); }
          50% { opacity: 0.8; transform: translateY(-20px) scaleY(1.1); }
        }

        @keyframes wave {
          0%, 100% { transform: translateX(-100%) scaleY(1); }
          50% { transform: translateX(100%) scaleY(1.2); }
        }
      `}</style>
    </div>
  );
};

export default SeraphicCLI;