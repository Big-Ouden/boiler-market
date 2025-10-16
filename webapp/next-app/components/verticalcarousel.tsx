import { Swiper, SwiperSlide } from 'swiper/react';
import { Autoplay } from 'swiper/modules';
import 'swiper/css';
import 'swiper/css/navigation';
import 'swiper/css/pagination';

const items = [1, 2, 3 ,4, 5, 6];

const messages = [
  "message 1",
  "message 2",
  "message 3",
  "message 4",
  "message 5",
  "message 6",
];

export default function VerticalCarousel() {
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
      pagination={{ clickable: true }}
      navigation
      modules={[Autoplay]}
      style={{ height: '500px' }}
    >
      {messages.map((msg, index) => (
        <SwiperSlide key={index} className="flex justify-center items-center bg-gray-800 h-20 rounded-md">
          {msg}
        </SwiperSlide>
      ))}
    </Swiper>
  );
}
