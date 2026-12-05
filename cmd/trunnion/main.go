// SPDX-License-Identifier: GPL-3.0-or-later

// Command trunnion is the Trunnion firmware for the Raspberry Pi Pico 2 W.
//
// Build with TinyGo: make build (or: tinygo build -target=pico2-w ./cmd/trunnion)
package main

import (
	"time"
)

func main() {
	// Give USB CDC a moment to enumerate so early log lines are not lost.
	time.Sleep(2 * time.Second)
	println("trunnion: starting")

	for {
		println("trunnion: alive")
		time.Sleep(5 * time.Second)
	}
}
