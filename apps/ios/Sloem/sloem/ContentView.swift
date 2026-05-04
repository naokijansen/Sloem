//
//  ContentView.swift
//  sloem
//
//  Created by Naoki Kanado on 04/05/2026.
//

import SwiftUI

struct ContentView: View {
    private let background = Color(hex: "F5F0E8")
    private let forest = Color(hex: "2D4A3E")

    var body: some View {
        TabView {
            TodayView()
                .tabItem {
                    Image(systemName: "sun.horizon")
                        .fontWeight(.thin)
                    Text("Today")
                }

            CalendarView()
                .tabItem {
                    Image(systemName: "calendar")
                        .fontWeight(.thin)
                    Text("Calendar")
                }

            KeptView()
                .tabItem {
                    Image(systemName: "bookmark")
                        .fontWeight(.thin)
                    Text("Kept")
                }

            PlaceholderTab(title: "Settings")
                .tabItem {
                    Image(systemName: "gear")
                        .fontWeight(.thin)
                    Text("Settings")
                }
        }
        .tint(forest)
        .background(background)
    }
}

private struct PlaceholderTab: View {
    let title: String

    var body: some View {
        ZStack {
            Color(hex: "F5F0E8")
                .ignoresSafeArea()

            Text(title)
                .font(.custom("Lora", size: 32).weight(.semibold))
                .foregroundStyle(Color(hex: "1A1614"))
        }
    }
}

extension View {
    func statusBarBlur() -> some View {
        overlay(alignment: .top) {
            Rectangle()
                .fill(.ultraThinMaterial)
                .frame(height: 72)
                .mask {
                    LinearGradient(
                        stops: [
                            .init(color: .black, location: 0),
                            .init(color: .black, location: 0.55),
                            .init(color: .clear, location: 1)
                        ],
                        startPoint: .top,
                        endPoint: .bottom
                    )
                }
                .ignoresSafeArea(edges: .top)
                .allowsHitTesting(false)
        }
    }
}

#Preview {
    ContentView()
        .environment(PoemStore())
}
