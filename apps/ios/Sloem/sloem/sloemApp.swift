//
//  sloemApp.swift
//  sloem
//
//  Created by Naoki Kanado on 04/05/2026.
//

import SwiftUI

@main
struct sloemApp: App {
    @AppStorage("hasCompletedOnboarding") private var hasCompletedOnboarding = false
    private let poemStore = PoemStore()

    var body: some Scene {
        WindowGroup {
            Group {
                if hasCompletedOnboarding {
                    ContentView()
                } else {
                    OnboardingView()
                }
            }
            .environment(poemStore)
        }
    }
}
