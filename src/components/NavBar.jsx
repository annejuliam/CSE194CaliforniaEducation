import { useLayoutEffect, useRef } from "react";
import Box from "@mui/material/Box";

export default function NavBar() {
    const headerRef = useRef(null);

    useLayoutEffect(() => {
        const header = headerRef.current;
        if (!header) return;

        const root = document.documentElement;

        const update = () => {
            root.style.setProperty(
                "--header-height",
                `${header.offsetHeight}px`
            );
        };

        update();

        const observer = new ResizeObserver(update);
        observer.observe(header);

        return () => {
            observer.disconnect();
            root.style.removeProperty("--header-height");
        };
    }, []);

    return (
        <Box
            ref={headerRef}
            component="header"
            sx={{
                position: "sticky",
                top: 0,
                zIndex: 1000,
                bgcolor: "background.paper",
                borderBottom: 1,
                borderColor: "divider",
            }}
        >
            <Box
                component="nav"
                sx={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    px: 2,
                    py: 1,
                }}
            >
                <h1>
                    <a href="#about">
                        CSE 194: Education Equality in California
                    </a>
                </h1>

                <ul>
                    <li><a href="#about">About</a></li>
                    <li><a href="#explore-map">Explore Map</a></li>
                    <li><a href="#comparison">Compare Schools</a></li>
                    <li><a href="#sources">Data & Sources</a></li>
                </ul>
            </Box>
        </Box>
    );
}
