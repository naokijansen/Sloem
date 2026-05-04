//
//  CalendarView.swift
//  sloem
//

import SwiftUI

struct CalendarView: View {
    @Environment(PoemStore.self) private var poemStore

    private let background = Color(hex: "F5F0E8")
    private let text = Color(hex: "1A1614")
    private let forest = Color(hex: "2D4A3E")
    private let cal = Calendar.current
    private let weekdays = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    private let gridColumns = Array(repeating: GridItem(.flexible(), spacing: 0), count: 7)

    @State private var displayedMonth: Date = {
        let c = Calendar.current
        let comps = c.dateComponents([.year, .month], from: Date())
        return c.date(from: comps) ?? Date()
    }()
    @State private var selectedDate: Date = Calendar.current.startOfDay(for: Date())

    private var isCurrentMonth: Bool {
        cal.component(.year, from: displayedMonth) == cal.component(.year, from: Date()) &&
        cal.component(.month, from: displayedMonth) == cal.component(.month, from: Date())
    }

    private var daysInMonth: [Date?] {
        let comps = cal.dateComponents([.year, .month], from: displayedMonth)
        guard let start = cal.date(from: comps),
              let range = cal.range(of: .day, in: .month, for: start) else { return [] }
        let firstWeekday = (cal.component(.weekday, from: start) + 5) % 7
        var days: [Date?] = Array(repeating: nil, count: firstWeekday)
        for day in range {
            if let date = cal.date(byAdding: .day, value: day - 1, to: start) {
                days.append(date)
            }
        }
        return days
    }

    private var selectedPoem: Poem? {
        guard isSameMonth(selectedDate, displayedMonth),
              poemStore.hasUnlockedPoem(on: selectedDate) else { return nil }
        return poemStore.poem(for: selectedDate)
    }

    private func changeMonth(by offset: Int) {
        if let newMonth = cal.date(byAdding: .month, value: offset, to: displayedMonth) {
            displayedMonth = newMonth
        }
    }

    private func isSameMonth(_ lhs: Date, _ rhs: Date) -> Bool {
        cal.component(.year, from: lhs) == cal.component(.year, from: rhs) &&
        cal.component(.month, from: lhs) == cal.component(.month, from: rhs)
    }

    var body: some View {
        NavigationStack {
            ZStack {
                background.ignoresSafeArea()
                ScrollView {
                    VStack(alignment: .leading, spacing: 0) {
                        monthHeader.padding(.bottom, 28)
                        calendarGrid.padding(.bottom, 28)

                        if let poem = selectedPoem {
                            Rectangle()
                                .fill(text.opacity(0.1))
                                .frame(maxWidth: .infinity).frame(height: 1)
                                .padding(.bottom, 20)

                            NavigationLink {
                                PoemDetailView(poem: poem)
                            } label: {
                                poemCard(date: selectedDate, poem: poem)
                            }
                            .buttonStyle(.plain)
                        }
                    }
                    .padding(.horizontal, 28)
                    .padding(.top, 20)
                    .padding(.bottom, 40)
                }
            }
            .statusBarBlur()
            .navigationBarHidden(true)
        }
    }

    private var monthHeader: some View {
        HStack {
            Button { changeMonth(by: -1) } label: {
                Image(systemName: "chevron.left")
                    .font(.system(size: 16, weight: .light))
                    .foregroundStyle(text.opacity(0.5))
            }
            .buttonStyle(.plain)
            Spacer()
            Text(displayedMonth.formatted(.dateTime.month(.wide).year()))
                .font(.custom("Lora-Bold", size: 28))
                .foregroundStyle(text)
            Spacer()
            Button { changeMonth(by: 1) } label: {
                Image(systemName: "chevron.right")
                    .font(.system(size: 16, weight: .light))
                    .foregroundStyle(text.opacity(isCurrentMonth ? 0.2 : 0.5))
            }
            .buttonStyle(.plain)
            .disabled(isCurrentMonth)
        }
    }

    private var calendarGrid: some View {
        LazyVGrid(columns: gridColumns, spacing: 0) {
            ForEach(weekdays, id: \.self) { day in
                Text(day)
                    .font(.system(size: 10))
                    .foregroundStyle(text.opacity(0.35))
                    .frame(maxWidth: .infinity)
                    .padding(.bottom, 8)
            }
            ForEach(Array(daysInMonth.enumerated()), id: \.offset) { _, date in
                if let date = date {
                    dayCellButton(date)
                } else {
                    Color.clear.frame(height: 50)
                }
            }
        }
    }

    private func dayCellButton(_ date: Date) -> some View {
        let today = cal.startOfDay(for: Date())
        let dayStart = cal.startOfDay(for: date)
        let hasPoem = poemStore.hasUnlockedPoem(on: dayStart)
        let isToday = dayStart == today
        let isSelected = hasPoem && dayStart == selectedDate

        return Button {
            selectedDate = dayStart
        } label: {
            VStack(spacing: 3) {
                ZStack {
                    if isSelected {
                        Circle().fill(forest).frame(width: 32, height: 32)
                    } else if isToday {
                        Circle().strokeBorder(forest, lineWidth: 1).frame(width: 32, height: 32)
                    }
                    Text("\(cal.component(.day, from: date))")
                        .font(.system(size: 15))
                        .foregroundStyle(
                            isSelected ? Color.white :
                            hasPoem ? text : text.opacity(0.2)
                        )
                }
                .frame(width: 36, height: 36)
                Circle()
                    .fill(isSelected ? Color.white : forest)
                    .frame(width: 4, height: 4)
                    .opacity(hasPoem ? 1 : 0)
            }
            .frame(maxWidth: .infinity, minHeight: 50)
        }
        .buttonStyle(.plain)
        .disabled(!hasPoem)
    }

    private func poemCard(date: Date, poem: Poem) -> some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("\(date.formatted(.dateTime.day().month(.wide).year())) · \(poem.author)")
                .font(.system(size: 12))
                .foregroundStyle(text.opacity(0.5))
            Text(poem.title)
                .font(.custom("Lora-Bold", size: 22))
                .foregroundStyle(text)
            Text(poem.text.split(separator: "\n", omittingEmptySubsequences: true).prefix(3).joined(separator: "\n"))
                .font(.system(size: 15))
                .lineSpacing(5)
                .foregroundStyle(text.opacity(0.72))
            Text("OPEN POEM →")
                .font(.system(size: 12, weight: .semibold))
                .tracking(0.8)
                .foregroundStyle(forest)
                .padding(.top, 4)
        }
        .padding(20)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(text.opacity(0.04))
        .clipShape(RoundedRectangle(cornerRadius: 10))
    }
}

#Preview {
    CalendarView()
        .environment(PoemStore())
}
