//
//  KeptView.swift
//  sloem
//

import SwiftUI

struct KeptView: View {
    @Environment(PoemStore.self) private var poemStore

    private let background = Color(hex: "F5F0E8")
    private let text = Color(hex: "1A1614")
    private let forest = Color(hex: "2D4A3E")

    var body: some View {
        NavigationStack {
            ZStack {
                background.ignoresSafeArea()
                keptContent
            }
            .statusBarBlur()
            .navigationBarHidden(true)
        }
    }

    @ViewBuilder
    private var keptContent: some View {
        let kept = poemStore.keptList
        if kept.isEmpty {
            VStack(spacing: 12) {
                Text("Nothing kept yet")
                    .font(.custom("Lora-Bold", size: 24))
                    .foregroundStyle(text)
                Text("Tap the bookmark on any poem to keep it here.")
                    .font(.system(size: 15))
                    .foregroundStyle(text.opacity(0.5))
                    .multilineTextAlignment(.center)
                    .padding(.horizontal, 40)
            }
        } else {
            ScrollView {
                VStack(alignment: .leading, spacing: 0) {
                    Text("Kept")
                        .font(.custom("Lora-Bold", size: 38))
                        .foregroundStyle(text)
                        .padding(.bottom, 24)

                    divider

                    ForEach(kept.indices, id: \.self) { i in
                        NavigationLink {
                            PoemDetailView(poem: kept[i].poem)
                        } label: {
                            keptRow(poem: kept[i].poem, date: kept[i].date)
                        }
                        .buttonStyle(.plain)

                        divider
                    }
                }
                .padding(.horizontal, 28)
                .padding(.top, 20)
                .padding(.bottom, 40)
            }
        }
    }

    private var divider: some View {
        Rectangle()
            .fill(text.opacity(0.12))
            .frame(maxWidth: .infinity)
            .frame(height: 1)
    }

    private func keptRow(poem: Poem, date: Date) -> some View {
        HStack(alignment: .center) {
            VStack(alignment: .leading, spacing: 4) {
                Text(poem.title)
                    .font(.custom("Lora-Bold", size: 20))
                    .foregroundStyle(text)
                Text(poem.author)
                    .font(.system(size: 14))
                    .foregroundStyle(text.opacity(0.55))
            }

            Spacer()

            Text(date.formatted(.dateTime.day().month(.abbreviated)))
                .font(.system(size: 13))
                .foregroundStyle(text.opacity(0.45))
        }
        .padding(.vertical, 18)
        .contentShape(Rectangle())
    }
}

#Preview {
    KeptView()
        .environment(PoemStore())
}
