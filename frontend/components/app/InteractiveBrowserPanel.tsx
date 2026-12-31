"use client";

import { useEffect, useRef, useState } from "react";
import type { KeyboardEvent, PointerEvent } from "react";

import { getAgentBaseUrl } from "@/lib/agent_config";

type BrowserFrame = {
    type: "frame";
    mime: string;
    base64: string;
    width: number;
    height: number;
    title: string;
    url: string;
};

export function InteractiveBrowserPanel({ taskId }: { taskId: string }) {
    const [frame, setFrame] = useState<BrowserFrame | null>(null);
    const [connected, setConnected] = useState(false);
    const socketRef = useRef<WebSocket | null>(null);
    const imageRef = useRef<HTMLImageElement | null>(null);

    useEffect(() => {
        const baseUrl = getAgentBaseUrl().replace(/^http:/, "ws:").replace(/^https:/, "wss:");
        const socket = new WebSocket(`${baseUrl}/tasks/${encodeURIComponent(taskId)}/browser`);
        socketRef.current = socket;
        socket.onopen = () => setConnected(true);
        socket.onclose = () => setConnected(false);
        socket.onerror = () => setConnected(false);
        socket.onmessage = (event) => {
            const message = JSON.parse(event.data) as BrowserFrame;
            if (message.type === "frame") setFrame(message);
        };
        return () => {
            socket.close();
            socketRef.current = null;
        };
    }, [taskId]);

    const send = (event: Record<string, unknown>) => {
        const socket = socketRef.current;
        if (socket?.readyState === WebSocket.OPEN) socket.send(JSON.stringify(event));
    };

    const point = (event: PointerEvent<HTMLImageElement>) => {
        const rect = event.currentTarget.getBoundingClientRect();
        return {
            x: Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width)),
            y: Math.max(0, Math.min(1, (event.clientY - rect.top) / rect.height)),
        };
    };

    const onKeyDown = (event: KeyboardEvent<HTMLImageElement>) => {
        if (event.ctrlKey || event.altKey || event.metaKey) {
            const modifiers = [event.ctrlKey && "Control", event.altKey && "Alt", event.metaKey && "Meta"]
                .filter(Boolean);
            send({ action: "key", key: [...modifiers, event.key].join("+") });
        } else if (event.key.length === 1) {
            send({ action: "text", text: event.key });
        } else {
            send({ action: "key", key: event.key === " " ? "Space" : event.key });
        }
        event.preventDefault();
    };

    return (
        <figure className="flex min-h-[280px] flex-1 flex-col overflow-hidden rounded-lg border border-border bg-background shadow-inner lg:min-h-0">
            {frame ? (
                <img
                    ref={imageRef}
                    src={`data:${frame.mime};base64,${frame.base64}`}
                    alt="Interactive browser page. Click the page, then use your keyboard to complete verification."
                    tabIndex={0}
                    onPointerDown={(event) => {
                        imageRef.current?.focus();
                        event.currentTarget.setPointerCapture(event.pointerId);
                        send({ action: "down", ...point(event) });
                    }}
                    onPointerMove={(event) => {
                        if (event.buttons) send({ action: "move", ...point(event) });
                    }}
                    onPointerUp={(event) => {
                        send({ action: "up", ...point(event) });
                        event.currentTarget.releasePointerCapture(event.pointerId);
                    }}
                    onContextMenu={(event) => event.preventDefault()}
                    onKeyDown={onKeyDown}
                    onPaste={(event) => {
                        event.preventDefault();
                        send({ action: "text", text: event.clipboardData.getData("text").slice(0, 300) });
                    }}
                    onWheel={(event) => send({ action: "scroll", delta_y: event.deltaY })}
                    className="aspect-video w-full cursor-crosshair bg-black object-contain outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-ring"
                />
            ) : (
                <div className="flex min-h-[280px] flex-1 items-center justify-center text-sm text-muted-foreground">
                    {connected ? "Loading interactive browser…" : "Connecting to the paused browser…"}
                </div>
            )}
            <figcaption className="shrink-0 border-t border-border bg-card/95 px-3 py-2.5">
                <p className="truncate text-sm font-medium text-foreground">
                    {frame?.title || "Interactive browser"}
                </p>
                <p className="truncate text-xs text-muted-foreground">
                    {connected ? "Click the page and use your keyboard to finish verification, then continue." : frame?.url}
                </p>
            </figcaption>
        </figure>
    );
}
