//
//  OnboardingView.swift
//  sloem
//
//  Created by Naoki Kanado on 04/05/2026.
//

import SwiftUI
import UserNotifications

struct OnboardingView: View {
    @AppStorage("hasCompletedOnboarding") private var hasCompletedOnboarding = false
    @State private var page = 0

    private let background = Color(hex: "F5F0E8")
    private let text = Color(hex: "1A1614")
    private let forest = Color(hex: "2D4A3E")
    private let amber = Color(hex: "C9A96E")
    private let surface = Color(hex: "EDE8DF")

    var body: some View {
        TabView(selection: $page) {
            welcomeScreen.tag(0)
            expectationScreen.tag(1)
            tasteScreen.tag(2)
            notificationsScreen.tag(3)
        }
        .tabViewStyle(.page)
        .background(background)
        .ignoresSafeArea()
    }

    private var welcomeScreen: some View {
        OnboardingScreen(background: background) {
            Image(systemName: "bird")
                .font(.system(size: 72))
                .foregroundStyle(forest)

            Text("One poem, every morning.")
                .displayStyle(size: 44, color: text)
                .multilineTextAlignment(.center)

            Text("No feed. No noise. Just one carefully chosen poem, waiting for you each day.")
                .bodyStyle(color: text.opacity(0.75))
                .multilineTextAlignment(.center)
        } button: {
            primaryButton("Get started") { page = 1 }
        }
    }

    private var expectationScreen: some View {
        OnboardingScreen(background: background) {
            ZStack {
                RoundedRectangle(cornerRadius: 18)
                    .fill(surface)
                    .frame(width: 180, height: 220)
                    .rotationEffect(.degrees(-8))
                    .offset(x: -22, y: 10)
                RoundedRectangle(cornerRadius: 18)
                    .fill(amber.opacity(0.35))
                    .frame(width: 180, height: 220)
                    .rotationEffect(.degrees(7))
                    .offset(x: 22, y: -4)
                RoundedRectangle(cornerRadius: 18)
                    .fill(surface)
                    .stroke(forest.opacity(0.18), lineWidth: 1)
                    .frame(width: 180, height: 220)
                    .overlay(alignment: .topLeading) {
                        VStack(alignment: .leading, spacing: 10) {
                            Capsule().fill(amber).frame(width: 54, height: 8)
                            Capsule().fill(text.opacity(0.16)).frame(width: 118, height: 8)
                            Capsule().fill(text.opacity(0.16)).frame(width: 92, height: 8)
                        }
                        .padding(26)
                    }
            }
            .padding(.bottom, 12)

            Text("A poem a day")
                .headingStyle(size: 36, color: text)

            Text("Each morning, Sloem delivers one curated poem. Read it, sit with it, save it. Come back tomorrow for the next one.")
                .bodyStyle(color: text.opacity(0.75))
                .multilineTextAlignment(.center)
        } button: {
            primaryButton("Sounds good") { page = 2 }
        }
    }

    private var tasteScreen: some View {
        OnboardingScreen(background: background) {
            Text("Here's what's waiting for you")
                .headingStyle(size: 34, color: text)
                .multilineTextAlignment(.center)

            VStack(alignment: .leading, spacing: 16) {
                HStack {
                    Text("May 26, 2026")
                        .labelStyle(color: text.opacity(0.55))
                    Spacer()
                    Image(systemName: "heart")
                        .font(.title3)
                        .foregroundStyle(forest)
                }

                VStack(alignment: .leading, spacing: 6) {
                    Text("The Road Not Taken")
                        .headingStyle(size: 28, color: text)
                    Text("Robert Frost")
                        .bodyStyle(color: text.opacity(0.65))
                }

                Text("Two roads diverged in a yellow wood,\nAnd sorry I could not travel both")
                    .bodyStyle(color: text.opacity(0.82))
                    .padding(.leading, 14)
                    .overlay(alignment: .leading) {
                        Rectangle()
                            .fill(amber)
                            .frame(width: 4)
                    }

                Text("Read poem →")
                    .labelStyle(color: forest)
            }
            .padding(24)
            .background(surface)
            .clipShape(RoundedRectangle(cornerRadius: 26))
            .shadow(color: text.opacity(0.08), radius: 18, x: 0, y: 10)
        } button: {
            primaryButton("I'm in") { page = 3 }
        }
    }

    private var notificationsScreen: some View {
        OnboardingScreen(background: background) {
            Image(systemName: "bell")
                .font(.system(size: 72))
                .foregroundStyle(forest)

            Text("Don't miss your poem")
                .headingStyle(size: 36, color: text)
                .multilineTextAlignment(.center)

            Text("Allow notifications and Sloem will let you know when your daily poem is ready. You can change this anytime.")
                .bodyStyle(color: text.opacity(0.75))
                .multilineTextAlignment(.center)
        } button: {
            VStack(spacing: 18) {
                primaryButton("Allow notifications") {
                    requestNotificationPermission()
                }

                Button("Maybe later") {
                    hasCompletedOnboarding = true
                }
                .font(.system(size: 14, weight: .semibold))
                .foregroundStyle(forest)
            }
        }
    }

    private func primaryButton(_ title: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Text(title)
                .font(.system(size: 17, weight: .semibold))
                .foregroundStyle(.white)
                .frame(maxWidth: .infinity)
                .padding(.vertical, 17)
                .background(forest)
                .clipShape(RoundedRectangle(cornerRadius: 18))
        }
    }

    private func requestNotificationPermission() {
        UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound, .badge]) { _, _ in
            DispatchQueue.main.async {
                hasCompletedOnboarding = true
            }
        }
    }
}

private struct OnboardingScreen<Content: View, ButtonContent: View>: View {
    let background: Color
    @ViewBuilder var content: Content
    @ViewBuilder var button: ButtonContent

    var body: some View {
        VStack(spacing: 28) {
            Spacer()

            VStack(spacing: 24) {
                content
            }
            .padding(.horizontal, 28)

            Spacer()

            button
                .padding(.horizontal, 24)
                .padding(.bottom, 54)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(background)
    }
}

private extension Text {
    func displayStyle(size: CGFloat, color: Color) -> some View {
        self.font(.custom("Lora-Bold", size: size))
            .foregroundStyle(color)
    }

    func headingStyle(size: CGFloat, color: Color) -> some View {
        self.font(.custom("Lora-Bold", size: size))
            .foregroundStyle(color)
    }

    func bodyStyle(color: Color) -> some View {
        self.font(.system(size: 18, weight: .regular))
            .lineSpacing(5)
            .foregroundStyle(color)
    }

    func labelStyle(color: Color) -> some View {
        self.font(.system(size: 14, weight: .semibold))
            .tracking(0.8)
            .foregroundStyle(color)
    }
}

extension Color {
    init(hex: String) {
        let scanner = Scanner(string: hex)
        var value: UInt64 = 0
        scanner.scanHexInt64(&value)

        let red = Double((value >> 16) & 0xFF) / 255.0
        let green = Double((value >> 8) & 0xFF) / 255.0
        let blue = Double(value & 0xFF) / 255.0

        self.init(red: red, green: green, blue: blue)
    }
}

#Preview {
    OnboardingView()
}
