import { useEffect, useState } from "react";
import { Swiper, SwiperSlide } from "swiper/react";
import { Autoplay } from "swiper/modules";
import "swiper/css";
import "swiper/css/navigation";
import "swiper/css/pagination";

export default function VerticalCarousel() {
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    const ws = new WebSocket("ws://127.0.0.1:7000/ws/comments");

    ws.onopen = () => {
      console.log("✅ WebSocket connecté");
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log("📩 Nouveau message :", data);

        const message = {
          title: data.title || "Untitled post",
          body: data.body || "",
          author: data.author || "Unknown",
          date: data.date_readable || "—",
          subreddit: data.subreddit || "",
          score: data.score || 0,
          url: data.url || null,
        };

        setMessages((prev) => [message, ...prev].slice(0, 50));
      } catch (err) {
        console.error("Erreur JSON :", err);
      }
    };

    ws.onclose = () => {
      console.log("❌ WebSocket déconnecté");
    };

    return () => ws.close();
  }, []);

  return (
    <Swiper
      key={messages.length}
      direction="vertical"
      slidesPerView={2}
      spaceBetween={15}
      loop={true}
      autoplay={{
        delay: 5000,
        disableOnInteraction: false,
      }}
      modules={[Autoplay]}
      style={{ height: "600px" }}
    >
      {messages.map((msg, index) => (
        <SwiperSlide key={index}>
          <div
            onClick={() => msg.url && window.open(msg.url, "_blank")}
            className="cursor-pointer bg-gray-900 text-white p-6 rounded-2xl shadow-lg border border-gray-800 flex flex-col justify-between h-full max-h-[320px] hover:shadow-gray-700/40 transition-shadow duration-300"
          >
            {/* Contenu principal */}
            <div className="overflow-hidden flex flex-col justify-between h-full">
              {/* Info subreddit et date */}
              <div className="flex justify-between items-center text-xs sm:text-sm text-gray-400 mb-2">
                <span>r/{msg.subreddit}</span>
                <span>{msg.date}</span>
              </div>

              {/* Titre en truncate */}
              <h3
                className="font-semibold mb-2 text-gray-100 text-base sm:text-lg md:text-xl leading-tight truncate"
                style={{ maxWidth: "100%" }}
                title={msg.title} // montre le titre complet au hover
              >
                {msg.title}
              </h3>

              {/* Corps du message */}
              <p className="text-gray-300 text-xs sm:text-sm md:text-base leading-relaxed whitespace-pre-line line-clamp-6 overflow-hidden">
                {msg.body}
              </p>

              {/* Footer fixe */}
              <div className="mt-4 flex justify-between items-center text-xs sm:text-sm text-gray-400">
                <span>👤 {msg.author}</span>
                <span>⬆️ {msg.score}</span>
              </div>
            </div>
          </div>
        </SwiperSlide>
      ))}
    </Swiper>
  );
}
