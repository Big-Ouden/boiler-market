import { useEffect, useState } from "react";
import { Swiper, SwiperSlide } from "swiper/react";
import { Autoplay } from "swiper/modules";
import "swiper/css";
import "swiper/css/navigation";
import "swiper/css/pagination";

export default function VerticalCarousel() {
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    // ✅ Connexion au websocket FastAPI
    const ws = new WebSocket("ws://127.0.0.1:8000/ws/comments");

    ws.onopen = () => {
      console.log("✅ WebSocket connecté");
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log("📩 Nouveau message :", data);

        // Tu peux adapter ici selon la structure de ton JSON
        const msg =
          data.title ||
          data.body?.slice(0, 100) + "..." ||
          JSON.stringify(data);

        // Garde uniquement les 50 derniers messages par exemple
        setMessages((prev) => [msg, ...prev].slice(0, 50));
      } catch (err) {
        console.error("Erreur JSON :", err);
      }
    };

    ws.onclose = () => {
      console.log("❌ WebSocket déconnecté");
    };

    return () => {
      ws.close();
    };
  }, []);

  return (
    <Swiper
      direction="vertical"
      slidesPerView={5}
      spaceBetween={10}
      loop={true}
      autoplay={{
        delay: 2000,
        disableOnInteraction: false,
      }}
      modules={[Autoplay]}
      style={{ height: "500px" }}
    >
      {messages.map((msg, index) => (
        <SwiperSlide
          key={index}
          className="flex justify-center items-center bg-gray-800 h-20 rounded-md text-white text-sm px-4"
        >
          {msg}
        </SwiperSlide>
      ))}
    </Swiper>
  );
}
