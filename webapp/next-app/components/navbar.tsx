import {
  Navbar as HeroUINavbar,
  NavbarContent,
  NavbarMenu,
  NavbarMenuToggle,
  NavbarBrand,
  NavbarItem,
  NavbarMenuItem,
} from "@heroui/navbar";
import { Button } from "@heroui/button";
import { Kbd } from "@heroui/kbd";
import { Link } from "@heroui/link";
import { Input } from "@heroui/input";
import { link as linkStyles } from "@heroui/theme";
import NextLink from "next/link";
import clsx from "clsx";
import SearchBar from "@/components/searchbar";

import { SearchProvider } from "./searchcontext";


import { siteConfig } from "@/config/site";
import { ThemeSwitch } from "@/components/theme-switch";
import {
  TwitterIcon,
  GithubIcon,
  DiscordIcon,
  HeartFilledIcon,
  SearchIcon,
  Logo,
} from "@/components/icons";

export const Navbar = () => {
  const searchInput = (
    <Input
      aria-label="Search"
      classNames={{
        inputWrapper: "bg-default-100",
        input: "text-sm",
      }}
      endContent={
        <Kbd className="hidden lg:inline-block" keys={["command"]}>
          K
        </Kbd>
      }
      labelPlacement="outside"
      placeholder="Search..."
      startContent={
        <SearchIcon className="text-base text-default-400 pointer-events-none flex-shrink-0" />
      }
      type="search"
    />
  );

  return (
    <HeroUINavbar maxWidth="2xl" position="sticky" className="bg-red">
      <NavbarContent justify="start">
        <NavbarBrand className="gap-3 max-w-fit">
          <NextLink className="flex items-center gap-2" href="/">
            <Logo />
            <p className="text-2xl bg-gradient-to-tr from-blue-boiler-dark to-blue-boiler-light bg-clip-text text-transparent font-bold font-bold text-inherit">Boilermarket</p>
          </NextLink>
        </NavbarBrand>
        <NavbarContent justify="end" className="gap-4 items-center">
          <SearchProvider>
            <SearchBar />
          </SearchProvider>
        </NavbarContent>

      </NavbarContent>
    </HeroUINavbar>
  );
};
