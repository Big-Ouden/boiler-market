"use client"

import { Link } from "@heroui/link";
import { Snippet } from "@heroui/snippet";
import { Code } from "@heroui/code";
import { button as buttonStyles } from "@heroui/theme";

import { siteConfig } from "@/config/site";
import { title, subtitle } from "@/components/primitives";
import { GithubIcon } from "@/components/icons";
import { Navbar } from "@heroui/navbar";

import MultiChart from "@/components/multichart";
import { LogoButton } from "@/components/logobutton";
import VerticalCarousel from "@/components/verticalcarousel";

const data = [
  {
    uv: 4000,
    pv: 2400,
    amt: 2400,
  },
  {
    uv: 3000,
    pv: 1398,
    amt: 2210,
  },
  {
    uv: 2000,
    pv: 9800,
    amt: 2290,
  },
  {
    uv: 2780,
    pv: 3908,
    amt: 2000,
  },
  {
    uv: 1890,
    pv: 4800,
    amt: 2181,
  },
  {
    uv: 2390,
    pv: 3800,
    amt: 2500,
  },
  {
    uv: 3490,
    pv: 4300,
    amt: 2100,
  },
];



export default function Home() {

  return (
    <section 
      className="flex flex-col items-center justify-center gap-4 py-8 md:py-10 w-[85vw] h-[85vh]"
    >
          <div className="flex flex-row items-center justify-center gap-10 w-full h-full">

            <div className="flex flex-col items-center justify-center gap-5 w-full h-full">
            
              <MultiChart data={data}/>
            
              <div className="bg-gray-800 rounded-lg">
                

                <LogoButton
                  src="/polymarket.png"
                  alt="Polymarket logo"
                  size={48}
                />
                <LogoButton
                  src="/stockmarket48.png"
                  alt="Stock market logo"
                  size={48}
                />
                <LogoButton
                  src="/crowd50.png"
                  alt="Crowd logo"
                  size={48}
                />
              </div>


              
            </div>      
            
          <div className="w-1/3 h-full">
            <VerticalCarousel/>
          </div>

          </div>
         
    </section>
  );
}

