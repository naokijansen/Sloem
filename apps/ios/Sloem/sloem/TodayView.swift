//
//  TodayView.swift
//  sloem
//
//  Created by Naoki Kanado on 04/05/2026.
//

import SwiftUI

struct TodayView: View {
    @Environment(PoemStore.self) private var poemStore

    private let background = Color(hex: "F5F0E8")
    private let text = Color(hex: "1A1614")
    private let forest = Color(hex: "2D4A3E")
    private let amber = Color(hex: "C9A96E")
    private let calendar = Calendar.current

    private var unlockedPoems: [(date: Date, poem: Poem)] {
        guard !poemStore.poems.isEmpty else { return [] }

        let today = calendar.startOfDay(for: Date())
        let firstDay = calendar.startOfDay(for: poemStore.firstPoemDate)
        let unlockedDayCount = (calendar.dateComponents([.day], from: firstDay, to: today).day ?? 0) + 1

        return (0..<max(unlockedDayCount, 0)).compactMap { index in
            let date = calendar.date(byAdding: .day, value: -index, to: today) ?? today
            return poemStore.poem(for: date).map { (date, $0) }
        }
    }

    var body: some View {
        NavigationStack {
            ZStack {
                background.ignoresSafeArea()

                ScrollView {
                    VStack(alignment: .leading, spacing: 0) {
                        topBar
                            .padding(.bottom, 28)

                        Text("This Week’s Sloems")
                            .font(.system(size: 12))
                            .foregroundStyle(text.opacity(0.5))
                            .padding(.bottom, 12)

                        divider

                        if unlockedPoems.isEmpty {
                            Text("No poems found")
                                .font(.custom("Lora-Bold", size: 28))
                                .foregroundStyle(text)
                                .frame(maxWidth: .infinity, alignment: .center)
                                .padding(.top, 80)
                        } else {
                            ForEach(Array(unlockedPoems.enumerated()), id: \.offset) { index, entry in
                                poemRow(date: entry.date, poem: entry.poem)

                                if index < unlockedPoems.count - 1 {
                                    divider
                                }
                            }
                        }
                    }
                    .padding(.horizontal, 28)
                    .padding(.top, 16)
                    .padding(.bottom, 32)
                }
            }
            .statusBarBlur()
            .navigationBarHidden(true)
        }
    }

    private var topBar: some View {
        Text("SLOEM")
            .font(.system(size: 11, weight: .semibold))
            .tracking(2.0)
            .foregroundStyle(text)
    }

    private var divider: some View {
        Rectangle()
            .fill(text.opacity(0.12))
            .frame(maxWidth: .infinity)
            .frame(height: 1)
    }

    private func poemRow(date: Date, poem: Poem) -> some View {
        HStack(alignment: .top, spacing: 18) {
            VStack(alignment: .leading, spacing: 14) {
                Text("\(formattedDate(date)) · \(poem.author)")
                    .font(.system(size: 12))
                    .foregroundStyle(text.opacity(0.5))

                Rectangle()
                    .fill(amber)
                    .frame(width: 24, height: 2)

                Text(poem.title)
                    .font(.custom("Lora-Bold", size: 28))
                    .foregroundStyle(text)
                    .fixedSize(horizontal: false, vertical: true)

                Text(excerpt(for: poem))
                    .font(.system(size: 16))
                    .lineSpacing(6)
                    .foregroundStyle(text.opacity(0.78))
                    .fixedSize(horizontal: false, vertical: true)

                NavigationLink {
                    PoemDetailView(poem: poem)
                } label: {
                    Text("Read poem →")
                        .font(.system(size: 13, weight: .medium))
                        .foregroundStyle(forest)
                }
                .buttonStyle(.plain)
            }

            Spacer(minLength: 8)

            Button { poemStore.toggleKept(poem) } label: {
                Image(systemName: poemStore.isKept(poem) ? "bookmark.fill" : "bookmark")
                    .font(.system(size: 21, weight: .thin))
                    .foregroundStyle(forest)
            }
            .padding(.top, 2)
        }
        .padding(.vertical, 24)
    }

    private func formattedDate(_ date: Date) -> String {
        date.formatted(.dateTime.weekday(.abbreviated).day().month(.abbreviated))
    }

    private func excerpt(for poem: Poem) -> String {
        poem.text
            .split(separator: "\n", omittingEmptySubsequences: true)
            .prefix(4)
            .joined(separator: "\n")
    }

    private func positiveModulo(_ value: Int, _ divisor: Int) -> Int {
        ((value % divisor) + divisor) % divisor
    }
}

struct PoemDetailView: View {
    let poem: Poem

    private let background = Color(hex: "F5F0E8")
    private let text = Color(hex: "1A1614")
    private let forest = Color(hex: "2D4A3E")
    private let amber = Color(hex: "C9A96E")

    var body: some View {
        ZStack {
            background.ignoresSafeArea()

            ScrollView {
                VStack(alignment: .leading, spacing: 22) {
                    VStack(alignment: .leading, spacing: 10) {
                        Text(poem.title)
                            .font(.custom("Lora-Bold", size: 38))
                            .foregroundStyle(text)

                        Text(poem.author)
                            .font(.system(size: 17))
                            .foregroundStyle(text.opacity(0.72))
                    }

                    Rectangle()
                        .fill(amber)
                        .frame(width: 78, height: 2)

                    VStack(alignment: .leading, spacing: 8) {
                        ForEach(Array(poem.text.split(separator: "\n", omittingEmptySubsequences: false).enumerated()), id: \.offset) { _, line in
                            Text(String(line))
                                .font(.system(size: 18))
                                .lineSpacing(6)
                                .foregroundStyle(text.opacity(0.86))
                        }
                    }
                }
                .padding(28)
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            .scrollContentBackground(.hidden)
        }
        .statusBarBlur()
        .background(background.ignoresSafeArea())
        .navigationTitle("")
        .navigationBarTitleDisplayMode(.inline)
        .tint(forest)
        .toolbarBackground(background, for: .navigationBar)
        .toolbarBackground(.visible, for: .navigationBar)
    }
}

#Preview {
    TodayView()
        .environment(PoemStore())
}
