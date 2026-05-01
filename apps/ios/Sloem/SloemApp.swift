import SwiftUI
import Observation
import UserNotifications

@main
struct SloemApp: App {
    @State private var store = SloemStore()

    var body: some Scene {
        WindowGroup {
            RootView()
                .environment(store)
        }
    }
}

// MARK: - Model

struct Poem: Identifiable, Hashable, Codable {
    let id: String
    let title: String
    let poet: String
    let year: Int
    let tags: [String: Double]
    let lines: [String]
}

struct TasteAxis: Identifiable, Hashable {
    let id: String
    let a: String
    let b: String
    let promptA: String
    let promptB: String
}

struct ReadingEntry: Identifiable, Hashable {
    let id: String
    let date: Date
    let poem: Poem
}

enum AppTab: String, Codable, CaseIterable, Hashable {
    case today
    case archive
    case kept
    case profile
}

enum SloemData {
    static let axes: [TasteAxis] = [
        .init(id: "mood", a: "Solitude", b: "Community", promptA: "Quiet and alone", promptB: "Among people"),
        .init(id: "tone", a: "Melancholy", b: "Vitality", promptA: "A pensive ache", promptB: "A bright pulse"),
        .init(id: "voice", a: "Abstract", b: "Concrete", promptA: "Ideas and feelings", promptB: "Things you can touch"),
        .init(id: "time", a: "Modern", b: "Classical", promptA: "Of our century", promptB: "From the canon"),
        .init(id: "world", a: "Spiritual", b: "Secular", promptA: "The unseen", promptB: "The everyday"),
        .init(id: "gaze", a: "Inward", b: "Outward", promptA: "Toward the self", promptB: "Toward the world")
    ]

    static let poems: [Poem] = [
        .init(
            id: "road-not-taken",
            title: "The Road Not Taken",
            poet: "Robert Frost",
            year: 1916,
            tags: ["mood": -0.8, "tone": 0.1, "voice": 0.4, "time": 0.8, "world": 0.1, "gaze": -0.4],
            lines: [
                "Two roads diverged in a yellow wood,",
                "And sorry I could not travel both",
                "And be one traveler, long I stood",
                "And looked down one as far as I could",
                "To where it bent in the undergrowth;",
                "",
                "Then took the other, as just as fair,",
                "And having perhaps the better claim,",
                "Because it was grassy and wanted wear;",
                "Though as for that the passing there",
                "Had worn them really about the same,"
            ]
        ),
        .init(
            id: "ozymandias",
            title: "Ozymandias",
            poet: "Percy Bysshe Shelley",
            year: 1818,
            tags: ["mood": -0.2, "tone": -0.5, "voice": 0.5, "time": 0.9, "world": 0.2, "gaze": 0.8],
            lines: [
                "I met a traveller from an antique land,",
                "Who said, Two vast and trunkless legs of stone",
                "Stand in the desert. Near them, on the sand,",
                "Half sunk a shattered visage lies, whose frown,",
                "And wrinkled lip, and sneer of cold command,"
            ]
        ),
        .init(
            id: "she-walks",
            title: "She Walks in Beauty",
            poet: "Lord Byron",
            year: 1814,
            tags: ["mood": -0.1, "tone": 0.7, "voice": 0.2, "time": 0.8, "world": 0.3, "gaze": 0.2],
            lines: [
                "She walks in beauty, like the night",
                "Of cloudless climes and starry skies;",
                "And all that's best of dark and bright",
                "Meet in her aspect and her eyes;",
                "Thus mellowed to that tender light",
                "Which heaven to gaudy day denies."
            ]
        ),
        .init(
            id: "if",
            title: "If-",
            poet: "Rudyard Kipling",
            year: 1910,
            tags: ["mood": 0.6, "tone": 0.8, "voice": 0.1, "time": 0.5, "world": 0.1, "gaze": -0.2],
            lines: [
                "If you can keep your head when all about you",
                "Are losing theirs and blaming it on you,",
                "If you can trust yourself when all men doubt you,",
                "But make allowance for their doubting too;",
                "If you can wait and not be tired by waiting,"
            ]
        ),
        .init(
            id: "do-not-go-gentle",
            title: "Do Not Go Gentle",
            poet: "Dylan Thomas",
            year: 1947,
            tags: ["mood": 0.1, "tone": 0.9, "voice": -0.2, "time": -0.3, "world": 0.4, "gaze": 0.2],
            lines: [
                "Do not go gentle into that good night,",
                "Old age should burn and rave at close of day;",
                "Rage, rage against the dying of the light."
            ]
        ),
        .init(
            id: "annabel-lee",
            title: "Annabel Lee",
            poet: "Edgar Allan Poe",
            year: 1849,
            tags: ["mood": -0.7, "tone": -0.7, "voice": 0.6, "time": 0.9, "world": 0.5, "gaze": -0.4],
            lines: [
                "It was many and many a year ago,",
                "In a kingdom by the sea,",
                "That a maiden there lived whom you may know",
                "By the name of Annabel Lee;"
            ]
        ),
        .init(
            id: "love-song",
            title: "The Love Song of J. Alfred Prufrock",
            poet: "T. S. Eliot",
            year: 1915,
            tags: ["mood": -0.8, "tone": -0.5, "voice": -0.4, "time": -0.2, "world": -0.4, "gaze": -0.9],
            lines: [
                "Let us go then, you and I,",
                "When the evening is spread out against the sky",
                "Like a patient etherized upon a table;"
            ]
        ),
        .init(
            id: "stopping-by-woods",
            title: "Stopping by Woods on a Snowy Evening",
            poet: "Robert Frost",
            year: 1923,
            tags: ["mood": -0.9, "tone": -0.1, "voice": 0.8, "time": 0.4, "world": -0.2, "gaze": -0.5],
            lines: [
                "Whose woods these are I think I know.",
                "His house is in the village though;",
                "He will not see me stopping here",
                "To watch his woods fill up with snow."
            ]
        ),
        .init(
            id: "im-nobody",
            title: "I'm Nobody! Who are you?",
            poet: "Emily Dickinson",
            year: 1891,
            tags: ["mood": -0.6, "tone": 0.3, "voice": -0.5, "time": 0.6, "world": -0.3, "gaze": -0.8],
            lines: [
                "I'm Nobody! Who are you?",
                "Are you Nobody too?",
                "Then there's a pair of us!",
                "Don't tell! they'd advertise."
            ]
        ),
        .init(
            id: "tyger",
            title: "The Tyger",
            poet: "William Blake",
            year: 1794,
            tags: ["mood": 0.2, "tone": 0.7, "voice": 0.5, "time": 1, "world": 0.8, "gaze": 0.9],
            lines: [
                "Tyger Tyger, burning bright,",
                "In the forests of the night;",
                "What immortal hand or eye,",
                "Could frame thy fearful symmetry?"
            ]
        ),
        .init(
            id: "hope",
            title: "Hope is the thing with feathers",
            poet: "Emily Dickinson",
            year: 1891,
            tags: ["mood": -0.2, "tone": 0.8, "voice": -0.1, "time": 0.6, "world": 0.7, "gaze": -0.5],
            lines: [
                "Hope is the thing with feathers",
                "That perches in the soul",
                "And sings the tune without the words",
                "And never stops at all"
            ]
        ),
        .init(
            id: "when-i-have-fears",
            title: "When I Have Fears",
            poet: "John Keats",
            year: 1818,
            tags: ["mood": -0.7, "tone": -0.4, "voice": -0.2, "time": 0.9, "world": 0.2, "gaze": -0.8],
            lines: [
                "When I have fears that I may cease to be",
                "Before my pen has gleaned my teeming brain,",
                "Before high-piled books, in charactery,",
                "Hold like rich garners the full ripening grain;"
            ]
        ),
        .init(
            id: "autumn-day",
            title: "Autumn Day",
            poet: "Rainer Maria Rilke",
            year: 1902,
            tags: ["mood": -0.6, "tone": -0.1, "voice": 0.7, "time": -0.1, "world": 0.6, "gaze": 0.2],
            lines: [
                "Lord, it is time. The summer was immense.",
                "Lay your shadow on the sundials,",
                "and on the meadows let the winds go free."
            ]
        ),
        .init(
            id: "shropshire",
            title: "A Shropshire Lad II",
            poet: "A. E. Housman",
            year: 1896,
            tags: ["mood": -0.2, "tone": 0.6, "voice": 0.9, "time": 0.7, "world": -0.1, "gaze": 0.6],
            lines: [
                "Loveliest of trees, the cherry now",
                "Is hung with bloom along the bough,",
                "And stands about the woodland ride",
                "Wearing white for Eastertide."
            ]
        )
    ]

    static func defaultTasteProfile() -> [String: Double] {
        Dictionary(uniqueKeysWithValues: axes.map { ($0.id, 0) })
    }

    static func poem(id: String) -> Poem? {
        poems.first { $0.id == id }
    }

    static func score(_ poem: Poem, profile: [String: Double]) -> Double {
        axes.reduce(0) { partial, axis in
            let desired = profile[axis.id] ?? 0
            let actual = poem.tags[axis.id] ?? 0
            return partial + (1 - abs(desired - actual) / 2)
        }
    }

    static func poemForDay(offset: Int, profile: [String: Double], excluded: Set<String> = []) -> Poem {
        let available = poems.filter { !excluded.contains($0.id) }
        let candidates = available.isEmpty ? poems : available
        let ranked = candidates.enumerated()
            .map { index, poem in
                let smallShuffle = Double(((offset + 3) * (index + 5)) % 11) / 100
                return (poem: poem, score: score(poem, profile: profile) + smallShuffle)
            }
            .sorted { $0.score > $1.score }
        return ranked[offset % max(1, ranked.count)].poem
    }

    static func buildReadingHistory(profile: [String: Double], count: Int, today: Date = Date()) -> [ReadingEntry] {
        let todayOffset = daysSinceEpoch(today)
        let start = max(0, todayOffset - count + 1)
        var seen = Set<String>()
        var rows: [ReadingEntry] = []

        for offset in start...todayOffset {
            let date = Calendar.current.date(byAdding: .day, value: offset, to: appEpoch) ?? today
            let poem = poemForDay(offset: offset, profile: profile, excluded: seen)
            seen.insert(poem.id)
            rows.append(.init(id: dateKey(date), date: date, poem: poem))
        }

        return rows.reversed()
    }

    static var appEpoch: Date {
        Calendar.current.date(from: DateComponents(year: 2026, month: 2, day: 23)) ?? Date()
    }

    static func daysSinceEpoch(_ date: Date) -> Int {
        let days = Calendar.current.dateComponents([.day], from: appEpoch, to: date).day ?? 0
        return max(0, days)
    }

    static func dateKey(_ date: Date) -> String {
        let formatter = DateFormatter()
        formatter.calendar = Calendar(identifier: .gregorian)
        formatter.dateFormat = "yyyy-MM-dd"
        return formatter.string(from: date)
    }
}

// MARK: - Store

@Observable
final class SloemStore {
    var isOnboarded: Bool {
        didSet { UserDefaults.standard.set(isOnboarded, forKey: Keys.onboarded) }
    }
    var isPaid: Bool {
        didSet { UserDefaults.standard.set(isPaid, forKey: Keys.paid) }
    }
    var isDarkMode: Bool {
        didSet { UserDefaults.standard.set(isDarkMode, forKey: Keys.darkMode) }
    }
    var fontSize: Double {
        didSet { UserDefaults.standard.set(fontSize, forKey: Keys.fontSize) }
    }
    var notificationTime: String {
        didSet {
            UserDefaults.standard.set(notificationTime, forKey: Keys.notificationTime)
            NotificationScheduler.scheduleDailyReminder(at: notificationTime)
        }
    }
    var selectedTab: AppTab = .today
    var presentedPoem: Poem?
    var showUpgradeSheet = false

    var savedPoemIDs: Set<String> {
        didSet { Self.save(Array(savedPoemIDs), key: Keys.savedPoemIDs) }
    }
    var notes: [String: String] {
        didSet { Self.save(notes, key: Keys.notes) }
    }
    var tasteProfile: [String: Double] {
        didSet { Self.save(tasteProfile, key: Keys.tasteProfile) }
    }

    init() {
        let defaults = UserDefaults.standard
        isOnboarded = defaults.bool(forKey: Keys.onboarded)
        isPaid = defaults.bool(forKey: Keys.paid)
        isDarkMode = defaults.bool(forKey: Keys.darkMode)
        fontSize = defaults.object(forKey: Keys.fontSize) as? Double ?? 17
        notificationTime = defaults.string(forKey: Keys.notificationTime) ?? "08:00"
        savedPoemIDs = Set(Self.load([String].self, key: Keys.savedPoemIDs) ?? ["road-not-taken", "ozymandias", "she-walks"])
        notes = Self.load([String: String].self, key: Keys.notes) ?? [:]
        tasteProfile = Self.load([String: Double].self, key: Keys.tasteProfile) ?? SloemData.defaultTasteProfile()
    }

    var history: [ReadingEntry] {
        SloemData.buildReadingHistory(profile: tasteProfile, count: isPaid ? 30 : 7)
    }

    var todayPoem: Poem {
        history.first?.poem ?? SloemData.poemForDay(offset: SloemData.daysSinceEpoch(Date()), profile: tasteProfile)
    }

    var savedPoems: [Poem] {
        SloemData.poems.filter { savedPoemIDs.contains($0.id) }
    }

    var notificationDate: Date {
        Self.date(from: notificationTime)
    }

    func completeOnboarding(with profile: [String: Double]) {
        tasteProfile = profile
        isOnboarded = true
        NotificationScheduler.requestPermissionAndSchedule(at: notificationTime)
        presentedPoem = SloemData.poemForDay(offset: SloemData.daysSinceEpoch(Date()), profile: profile)
    }

    func resetOnboarding() {
        isOnboarded = false
        selectedTab = .today
    }

    func toggleSave(_ poem: Poem) {
        if savedPoemIDs.contains(poem.id) {
            savedPoemIDs.remove(poem.id)
            return
        }

        guard isPaid || savedPoemIDs.count < 5 else {
            showUpgradeSheet = true
            return
        }

        savedPoemIDs.insert(poem.id)
    }

    func saveNote(_ text: String, for poem: Poem) {
        let trimmed = text.trimmingCharacters(in: .whitespacesAndNewlines)
        if trimmed.isEmpty {
            notes[poem.id] = nil
            return
        }

        guard notes[poem.id] != nil || isPaid || notes.count < 3 else {
            showUpgradeSheet = true
            return
        }

        notes[poem.id] = trimmed
    }

    func setNotificationDate(_ date: Date) {
        let components = Calendar.current.dateComponents([.hour, .minute], from: date)
        notificationTime = String(format: "%02d:%02d", components.hour ?? 8, components.minute ?? 0)
    }

    private static func save<T: Encodable>(_ value: T, key: String) {
        if let data = try? JSONEncoder().encode(value) {
            UserDefaults.standard.set(data, forKey: key)
        }
    }

    private static func load<T: Decodable>(_ type: T.Type, key: String) -> T? {
        guard let data = UserDefaults.standard.data(forKey: key) else { return nil }
        return try? JSONDecoder().decode(type, from: data)
    }

    private static func date(from time: String) -> Date {
        let parts = time.split(separator: ":").compactMap { Int($0) }
        return Calendar.current.date(
            bySettingHour: parts.first ?? 8,
            minute: parts.dropFirst().first ?? 0,
            second: 0,
            of: Date()
        ) ?? Date()
    }

    private enum Keys {
        static let onboarded = "sloem.native.onboarded"
        static let paid = "sloem.native.paid"
        static let darkMode = "sloem.native.darkMode"
        static let fontSize = "sloem.native.fontSize"
        static let notificationTime = "sloem.native.notificationTime"
        static let savedPoemIDs = "sloem.native.savedPoemIDs"
        static let notes = "sloem.native.notes"
        static let tasteProfile = "sloem.native.tasteProfile"
    }
}

enum NotificationScheduler {
    static func requestPermissionAndSchedule(at time: String) {
        UNUserNotificationCenter.current().requestAuthorization(options: [.alert, .sound, .badge]) { allowed, _ in
            guard allowed else { return }
            scheduleDailyReminder(at: time)
        }
    }

    static func scheduleDailyReminder(at time: String) {
        let parts = time.split(separator: ":").compactMap { Int($0) }
        var date = DateComponents()
        date.hour = parts.first ?? 8
        date.minute = parts.dropFirst().first ?? 0

        let content = UNMutableNotificationContent()
        content.title = "Your poem is ready"
        content.body = "One quiet page is waiting in Sloem."
        content.sound = .default

        let request = UNNotificationRequest(
            identifier: "sloem.daily-poem",
            content: content,
            trigger: UNCalendarNotificationTrigger(dateMatching: date, repeats: true)
        )

        UNUserNotificationCenter.current().removePendingNotificationRequests(withIdentifiers: ["sloem.daily-poem"])
        UNUserNotificationCenter.current().add(request)
    }
}

// MARK: - App Shell

struct RootView: View {
    @Environment(SloemStore.self) private var store

    var body: some View {
        @Bindable var store = store

        Group {
            if store.isOnboarded {
                MainTabView()
            } else {
                OnboardingView()
            }
        }
        .background(SloemStyle.background.ignoresSafeArea())
        .preferredColorScheme(store.isDarkMode ? .dark : .light)
        .sheet(item: $store.presentedPoem) { poem in
            PoemDetailView(poem: poem)
        }
        .sheet(isPresented: $store.showUpgradeSheet) {
            UpgradeView()
                .presentationDetents([.medium])
        }
    }
}

struct MainTabView: View {
    @Environment(SloemStore.self) private var store

    var body: some View {
        @Bindable var store = store

        TabView(selection: $store.selectedTab) {
            TodayView()
                .tabItem { Label("Today", systemImage: "sun.max") }
                .tag(AppTab.today)

            ArchiveView()
                .tabItem { Label("Archive", systemImage: "calendar") }
                .tag(AppTab.archive)

            KeptView()
                .tabItem { Label("Kept", systemImage: "bookmark") }
                .tag(AppTab.kept)

            ProfileView()
                .tabItem { Label("Profile", systemImage: "person") }
                .tag(AppTab.profile)
        }
        .tint(SloemStyle.accent)
    }
}

// MARK: - Onboarding

struct OnboardingView: View {
    @Environment(SloemStore.self) private var store
    @State private var page = 0
    @State private var axisIndex = 0
    @State private var workingTaste = SloemData.defaultTasteProfile()

    var body: some View {
        VStack(spacing: 0) {
            OnboardingDots(count: 5, current: page)
                .padding(.top, 18)

            Group {
                switch page {
                case 0:
                    OnboardingWelcome { page = 1 }
                case 1:
                    OnboardingExpectation(back: { page = 0 }, next: { page = 2 })
                case 2:
                    TasteChoice(
                        axis: SloemData.axes[axisIndex],
                        index: axisIndex,
                        count: SloemData.axes.count,
                        back: goBackFromTaste,
                        choose: chooseTaste
                    )
                case 3:
                    OnboardingSample(back: { page = 2 }, next: { page = 4 })
                default:
                    NotificationChoice(back: { page = 3 }) {
                        store.completeOnboarding(with: workingTaste)
                    }
                }
            }
        }
        .padding(.horizontal, 28)
        .background(SloemStyle.background)
    }

    private func goBackFromTaste() {
        if axisIndex == 0 {
            page = 1
        } else {
            axisIndex -= 1
        }
    }

    private func chooseTaste(_ value: Double) {
        let axis = SloemData.axes[axisIndex]
        workingTaste[axis.id] = value
        if axisIndex == SloemData.axes.count - 1 {
            page = 3
        } else {
            axisIndex += 1
        }
    }
}

struct OnboardingWelcome: View {
    let next: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            Spacer()
            RavenMark(size: 58)
                .frame(maxWidth: .infinity)
                .padding(.bottom, 44)

            Text("One poem,\nevery morning.")
                .font(.system(size: 42, weight: .semibold, design: .serif))
                .foregroundStyle(SloemStyle.ink)

            Text("No feed. No noise. Just one carefully chosen poem, waiting for you each day.")
                .font(.callout)
                .foregroundStyle(SloemStyle.muted)
                .lineSpacing(4)

            Spacer()
            PrimaryButton("Get started", action: next)
        }
        .padding(.bottom, 28)
    }
}

struct OnboardingExpectation: View {
    let back: () -> Void
    let next: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            BackButton(action: back)
            Spacer()

            ZStack {
                RoundedRectangle(cornerRadius: 10).fill(SloemStyle.surface).frame(width: 120, height: 148).rotationEffect(.degrees(-7)).offset(x: -16, y: 8)
                RoundedRectangle(cornerRadius: 10).fill(.white).frame(width: 120, height: 148).shadow(color: .black.opacity(0.08), radius: 18, y: 10)
                VStack(alignment: .leading, spacing: 8) {
                    Capsule().frame(width: 32, height: 2)
                    Text("The Road\nNot Taken")
                        .font(.system(.title3, design: .serif, weight: .semibold))
                    Text("Robert Frost")
                        .font(.caption)
                        .foregroundStyle(SloemStyle.muted)
                }
                .frame(width: 82, alignment: .leading)
            }
            .frame(maxWidth: .infinity)
            .padding(.bottom, 42)

            Text("A poem a day")
                .font(.system(size: 32, weight: .semibold, design: .serif))
                .foregroundStyle(SloemStyle.ink)

            Text("Read it, sit with it, keep it, or write a note. Tomorrow, the next poem arrives.")
                .font(.callout)
                .foregroundStyle(SloemStyle.muted)
                .lineSpacing(4)

            Spacer()
            PrimaryButton("Sounds good", action: next)
        }
        .padding(.bottom, 28)
    }
}

struct TasteChoice: View {
    let axis: TasteAxis
    let index: Int
    let count: Int
    let back: () -> Void
    let choose: (Double) -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            BackButton(action: back)

            HStack(spacing: 4) {
                ForEach(0..<count, id: \.self) { step in
                    Capsule()
                        .fill(step <= index ? SloemStyle.accent : SloemStyle.surface)
                        .frame(height: 3)
                }
            }
            .padding(.top, 18)

            Text("Calibrating your taste")
                .font(.caption.weight(.semibold))
                .textCase(.uppercase)
                .tracking(1.4)
                .foregroundStyle(SloemStyle.faint)
                .padding(.top, 16)

            Text("Where do you sit, today?")
                .font(.system(size: 29, weight: .semibold, design: .serif))
                .foregroundStyle(SloemStyle.ink)

            Text("Pick the one that calls more. There is no wrong answer.")
                .font(.callout)
                .foregroundStyle(SloemStyle.muted)

            Spacer()

            VStack(spacing: 14) {
                TasteButton(title: axis.a, subtitle: axis.promptA) { choose(-0.85) }
                TasteButton(title: axis.b, subtitle: axis.promptB) { choose(0.85) }
            }

            Spacer()
        }
    }
}

struct OnboardingSample: View {
    let back: () -> Void
    let next: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            BackButton(action: back)

            Text("Here is what is\nwaiting for you")
                .font(.system(size: 31, weight: .semibold, design: .serif))
                .foregroundStyle(SloemStyle.ink)
                .padding(.top, 36)

            Spacer()
            PoemSampleCard()
                .frame(maxWidth: .infinity)
            Spacer()
            PrimaryButton("I'm in", action: next)
        }
        .padding(.bottom, 28)
    }
}

struct NotificationChoice: View {
    let back: () -> Void
    let finish: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            BackButton(action: back)
            Spacer()
            Image(systemName: "bell")
                .font(.system(size: 42, weight: .light))
                .frame(maxWidth: .infinity)
                .padding(.bottom, 36)

            Text("Do not miss your poem")
                .font(.system(size: 31, weight: .semibold, design: .serif))
                .foregroundStyle(SloemStyle.ink)

            Text("Sloem can remind you when the daily poem is ready. You can change the time anytime.")
                .font(.callout)
                .foregroundStyle(SloemStyle.muted)
                .lineSpacing(4)

            Spacer()
            PrimaryButton("Allow notifications", action: finish)
            Button("Maybe later", action: finish)
                .buttonStyle(.plain)
                .font(.callout)
                .foregroundStyle(SloemStyle.muted)
                .frame(maxWidth: .infinity)
                .padding(.bottom, 28)
        }
    }
}

// MARK: - Today

struct TodayView: View {
    @Environment(SloemStore.self) private var store

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    HeaderMark()
                    Text("Your recent poems")
                        .font(.caption)
                        .foregroundStyle(SloemStyle.muted)
                        .padding(.bottom, 6)

                    ForEach(Array(store.history.enumerated()), id: \.element.id) { index, entry in
                        PoemPreviewCard(
                            poem: entry.poem,
                            dateLabel: index == 0 ? "Today" : entry.date.formatted(.dateTime.weekday(.wide).month(.wide).day()),
                            isSaved: store.savedPoemIDs.contains(entry.poem.id),
                            open: { store.presentedPoem = entry.poem },
                            toggleSave: { store.toggleSave(entry.poem) }
                        )
                    }
                }
                .padding(24)
            }
            .background(SloemStyle.background)
            .navigationTitle("")
            .hideIOSNavigationBar()
        }
    }
}

struct PoemPreviewCard: View {
    let poem: Poem
    let dateLabel: String
    let isSaved: Bool
    let open: () -> Void
    let toggleSave: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(alignment: .top) {
                VStack(alignment: .leading, spacing: 4) {
                    Text(dateLabel)
                        .font(.caption)
                        .foregroundStyle(SloemStyle.muted)
                    Text(poem.poet)
                        .font(.caption)
                        .foregroundStyle(SloemStyle.muted)
                }
                Spacer()
                Button(action: toggleSave) {
                    Image(systemName: isSaved ? "bookmark.fill" : "bookmark")
                        .foregroundStyle(isSaved ? SloemStyle.amber : SloemStyle.faint)
                }
                .buttonStyle(.plain)
                .accessibilityLabel(isSaved ? "Remove from kept" : "Keep poem")
            }

            Capsule()
                .fill(SloemStyle.ink.opacity(0.55))
                .frame(width: 34, height: 1)
                .padding(.vertical, 4)

            Text(poem.title)
                .font(.system(.title2, design: .serif, weight: .semibold))
                .foregroundStyle(SloemStyle.ink)

            VStack(alignment: .leading, spacing: 5) {
                ForEach(poem.lines.prefix(5), id: \.self) { line in
                    if !line.isEmpty {
                        Text(line)
                    }
                }
            }
            .font(.system(size: 16, design: .serif))
            .lineSpacing(5)
            .foregroundStyle(SloemStyle.ink.opacity(0.9))
        }
        .padding(.vertical, 22)
        .contentShape(Rectangle())
        .onTapGesture(perform: open)
        .overlay(alignment: .bottom) {
            Rectangle()
                .fill(SloemStyle.border)
                .frame(height: 1)
        }
    }
}

// MARK: - Archive

struct ArchiveView: View {
    @Environment(SloemStore.self) private var store

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    Text("Archive")
                        .font(.system(.largeTitle, design: .serif, weight: .semibold))
                        .foregroundStyle(SloemStyle.ink)

                    if !store.isPaid {
                        UpgradeInlineCard(
                            title: "Your 7-day poem diary",
                            message: "Free keeps the last week. Unlimited opens the full history.",
                            action: { store.showUpgradeSheet = true }
                        )
                    }

                    LazyVStack(spacing: 10) {
                        ForEach(store.history) { entry in
                            ArchiveRow(entry: entry)
                        }
                    }
                }
                .padding(24)
            }
            .background(SloemStyle.background)
            .navigationTitle("")
            .hideIOSNavigationBar()
        }
    }
}

struct ArchiveRow: View {
    @Environment(SloemStore.self) private var store
    let entry: ReadingEntry

    var body: some View {
        Button {
            store.presentedPoem = entry.poem
        } label: {
            HStack(spacing: 14) {
                VStack(spacing: 2) {
                    Text(entry.date.formatted(.dateTime.day()))
                        .font(.headline)
                    Text(entry.date.formatted(.dateTime.month(.abbreviated)))
                        .font(.caption2.weight(.semibold))
                        .foregroundStyle(SloemStyle.muted)
                }
                .frame(width: 48, height: 54)
                .background(SloemStyle.surface, in: RoundedRectangle(cornerRadius: 8))

                VStack(alignment: .leading, spacing: 3) {
                    Text(entry.poem.title)
                        .font(.system(.headline, design: .serif, weight: .semibold))
                        .foregroundStyle(SloemStyle.ink)
                    Text(entry.poem.poet)
                        .font(.caption)
                        .foregroundStyle(SloemStyle.muted)
                }
                Spacer()
                Image(systemName: "chevron.right")
                    .font(.caption)
                    .foregroundStyle(SloemStyle.faint)
            }
            .padding(14)
            .background(.white.opacity(0.9), in: RoundedRectangle(cornerRadius: 10))
        }
        .buttonStyle(.plain)
    }
}

// MARK: - Kept

struct KeptView: View {
    @Environment(SloemStore.self) private var store
    @State private var searchText = ""

    private var filtered: [Poem] {
        guard !searchText.trimmingCharacters(in: .whitespaces).isEmpty else {
            return store.savedPoems
        }
        let query = searchText.lowercased()
        return store.savedPoems.filter { poem in
            "\(poem.title) \(poem.poet) \(store.notes[poem.id] ?? "")".lowercased().contains(query)
        }
    }

    var body: some View {
        NavigationStack {
            List {
                if filtered.isEmpty {
                    ContentUnavailableView(
                        "Nothing kept yet",
                        systemImage: "bookmark",
                        description: Text("Save a poem and it will appear here.")
                    )
                    .listRowBackground(Color.clear)
                } else {
                    ForEach(filtered) { poem in
                        Button {
                            store.presentedPoem = poem
                        } label: {
                            HStack {
                                VStack(alignment: .leading, spacing: 4) {
                                    Text(poem.title)
                                        .font(.system(.headline, design: .serif, weight: .semibold))
                                    Text(poem.poet)
                                        .font(.caption)
                                        .foregroundStyle(SloemStyle.muted)
                                }
                                Spacer()
                                if store.notes[poem.id] != nil {
                                    Image(systemName: "square.and.pencil")
                                        .foregroundStyle(SloemStyle.amber)
                                }
                            }
                        }
                    }
                }

                if !store.isPaid {
                    Section {
                        UpgradeInlineCard(
                            title: "\(store.savedPoemIDs.count) of 5 keeps used",
                            message: "Upgrade to keep every poem that moves you.",
                            action: { store.showUpgradeSheet = true }
                        )
                    }
                    .listRowBackground(Color.clear)
                }
            }
            .scrollContentBackground(.hidden)
            .background(SloemStyle.background)
            .navigationTitle("Kept")
            .largeNavigationTitleDisplayMode()
            .searchable(text: $searchText, prompt: "Search kept poems")
        }
    }
}

// MARK: - Profile

struct ProfileView: View {
    @Environment(SloemStore.self) private var store

    var body: some View {
        @Bindable var store = store

        NavigationStack {
            Form {
                Section("Reading") {
                    LabeledContent("Poems read", value: "\(store.history.count)")
                    LabeledContent("Kept", value: "\(store.savedPoemIDs.count)")
                    LabeledContent("Notes", value: "\(store.notes.count)")
                }

                Section("Plan") {
                    HStack {
                        VStack(alignment: .leading, spacing: 4) {
                            Text(store.isPaid ? "Sloem Unlimited" : "Free")
                                .font(.headline)
                            Text(store.isPaid ? "Full archive, unlimited keeps and notes." : "7-day archive, 5 keeps, 3 notes.")
                                .font(.caption)
                                .foregroundStyle(SloemStyle.muted)
                        }
                        Spacer()
                        if !store.isPaid {
                            Button("Upgrade") {
                                store.showUpgradeSheet = true
                            }
                        }
                    }
                }

                Section("Preferences") {
                    DatePicker(
                        "Daily reminder",
                        selection: Binding(
                            get: { store.notificationDate },
                            set: { store.setNotificationDate($0) }
                        ),
                        displayedComponents: .hourAndMinute
                    )
                    Toggle("Night reading", isOn: $store.isDarkMode)
                    Slider(value: $store.fontSize, in: 15...22, step: 1) {
                        Text("Poem text size")
                    } minimumValueLabel: {
                        Text("A")
                    } maximumValueLabel: {
                        Text("A").font(.title3)
                    }
                }

                Section("Taste") {
                    ForEach(SloemData.axes) { axis in
                        VStack(alignment: .leading) {
                            HStack {
                                Text(axis.a)
                                Spacer()
                                Text(axis.b)
                            }
                            .font(.caption)
                            .foregroundStyle(SloemStyle.muted)
                            Slider(
                                value: Binding(
                                    get: { store.tasteProfile[axis.id] ?? 0 },
                                    set: { store.tasteProfile[axis.id] = $0 }
                                ),
                                in: -1...1,
                                step: 0.1
                            )
                        }
                    }
                }

                Section {
                    Button("Restart onboarding", role: .destructive) {
                        store.resetOnboarding()
                    }
                }
            }
            .scrollContentBackground(.hidden)
            .background(SloemStyle.background)
            .navigationTitle("Profile")
        }
    }
}

// MARK: - Poem Detail

struct PoemDetailView: View {
    @Environment(SloemStore.self) private var store
    @Environment(\.dismiss) private var dismiss
    let poem: Poem

    @State private var editingNote = false
    @State private var draft = ""

    var body: some View {
        VStack(spacing: 0) {
            HStack {
                Button {
                    dismiss()
                } label: {
                    Label("Close", systemImage: "chevron.left")
                        .labelStyle(.iconOnly)
                }

                Spacer()
                ShareLink(item: shareText) {
                    Image(systemName: "square.and.arrow.up")
                }
            }
            .font(.headline)
            .padding(.horizontal, 22)
            .padding(.top, 18)

            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    Text(poem.poet)
                        .font(.subheadline)
                        .foregroundStyle(SloemStyle.muted)

                    Capsule()
                        .fill(SloemStyle.ink.opacity(0.55))
                        .frame(width: 42, height: 1)
                        .padding(.vertical, 8)

                    Text(poem.title)
                        .font(.system(size: 34, weight: .semibold, design: .serif))
                        .foregroundStyle(SloemStyle.ink)

                    VStack(alignment: .leading, spacing: 6) {
                        ForEach(Array(poem.lines.enumerated()), id: \.offset) { _, line in
                            Text(line.isEmpty ? " " : line)
                        }
                    }
                    .font(.system(size: store.fontSize, design: .serif))
                    .lineSpacing(6)
                    .foregroundStyle(SloemStyle.ink)
                    .padding(.top, 6)

                    noteSection

                    Text("First published \(poem.year)")
                        .font(.caption)
                        .foregroundStyle(SloemStyle.faint)
                        .frame(maxWidth: .infinity)
                        .padding(.top, 28)
                }
                .padding(26)
                .padding(.bottom, 92)
            }
        }
        .background(SloemStyle.background)
        .safeAreaInset(edge: .bottom) {
            HStack {
                Button {
                    store.toggleSave(poem)
                } label: {
                    Label(store.savedPoemIDs.contains(poem.id) ? "Kept" : "Keep", systemImage: store.savedPoemIDs.contains(poem.id) ? "bookmark.fill" : "bookmark")
                }

                Spacer()
                Button {
                    store.selectedTab = .archive
                    dismiss()
                } label: {
                    Label("All days", systemImage: "calendar")
                }
            }
            .font(.caption.weight(.semibold))
            .textCase(.uppercase)
            .padding(.horizontal, 26)
            .padding(.vertical, 18)
            .background(.regularMaterial)
        }
        .onAppear {
            draft = store.notes[poem.id] ?? ""
        }
    }

    @ViewBuilder
    private var noteSection: some View {
        let note = store.notes[poem.id]

        VStack(alignment: .leading, spacing: 12) {
            Text("Your note")
                .font(.caption.weight(.semibold))
                .textCase(.uppercase)
                .tracking(1.2)
                .foregroundStyle(SloemStyle.faint)

            if editingNote {
                TextEditor(text: $draft)
                    .frame(minHeight: 120)
                    .padding(8)
                    .background(SloemStyle.surface, in: RoundedRectangle(cornerRadius: 10))

                HStack {
                    Button("Cancel") {
                        draft = note ?? ""
                        editingNote = false
                    }
                    Spacer()
                    Button("Save note") {
                        store.saveNote(draft, for: poem)
                        editingNote = false
                    }
                    .buttonStyle(.borderedProminent)
                }
            } else if let note {
                Button {
                    editingNote = true
                } label: {
                    Text(note)
                        .font(.system(.body, design: .serif))
                        .italic()
                        .foregroundStyle(SloemStyle.ink)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .padding(.leading, 12)
                        .overlay(alignment: .leading) {
                            Rectangle().fill(SloemStyle.amber).frame(width: 3)
                        }
                }
                .buttonStyle(.plain)
            } else {
                Button {
                    if store.isPaid || store.notes.count < 3 {
                        editingNote = true
                    } else {
                        store.showUpgradeSheet = true
                    }
                } label: {
                    Label(store.isPaid ? "Add a note" : "Add a note - \(3 - store.notes.count) left", systemImage: "plus")
                }
                .buttonStyle(.bordered)
            }
        }
        .padding(.top, 34)
    }

    private var shareText: String {
        "\(poem.title) by \(poem.poet)\n\n\(poem.lines.filter { !$0.isEmpty }.prefix(4).joined(separator: "\n"))"
    }
}

// MARK: - Reusable Views

struct UpgradeView: View {
    @Environment(SloemStore.self) private var store
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        VStack(spacing: 18) {
            RavenMark(size: 42)
            Text("Sloem Unlimited")
                .font(.system(.title, design: .serif, weight: .semibold))
            Text("Unlock your full poem diary, unlimited keeps, and notes on every poem.")
                .font(.callout)
                .foregroundStyle(SloemStyle.muted)
                .multilineTextAlignment(.center)
                .lineSpacing(4)

            Button("Start unlimited") {
                store.isPaid = true
                dismiss()
            }
            .buttonStyle(.borderedProminent)
            .controlSize(.large)
            .padding(.top, 8)

            Button("Maybe later") {
                dismiss()
            }
            .buttonStyle(.plain)
            .foregroundStyle(SloemStyle.muted)
        }
        .padding(28)
        .background(SloemStyle.background)
    }
}

struct UpgradeInlineCard: View {
    let title: String
    let message: String
    let action: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(title)
                .font(.system(.headline, design: .serif, weight: .semibold))
            Text(message)
                .font(.caption)
                .foregroundStyle(SloemStyle.muted)
            Button("Unlock") {
                action()
            }
            .buttonStyle(.borderedProminent)
            .controlSize(.small)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(16)
        .background(.white.opacity(0.9), in: RoundedRectangle(cornerRadius: 10))
    }
}

struct HeaderMark: View {
    var body: some View {
        HStack {
            Text("SLOEM")
                .font(.caption.weight(.bold))
                .tracking(2.4)
            Spacer()
            RavenMark(size: 24)
        }
        .foregroundStyle(SloemStyle.ink)
    }
}

struct OnboardingDots: View {
    let count: Int
    let current: Int

    var body: some View {
        HStack(spacing: 7) {
            ForEach(0..<count, id: \.self) { index in
                Circle()
                    .fill(index == current ? SloemStyle.ink : SloemStyle.faint.opacity(0.35))
                    .frame(width: 6, height: 6)
            }
        }
    }
}

struct PrimaryButton: View {
    let title: String
    let action: () -> Void

    init(_ title: String, action: @escaping () -> Void) {
        self.title = title
        self.action = action
    }

    var body: some View {
        Button(title, action: action)
            .buttonStyle(.borderedProminent)
            .controlSize(.large)
            .frame(maxWidth: .infinity)
    }
}

struct BackButton: View {
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            Image(systemName: "chevron.left")
                .font(.headline)
        }
        .buttonStyle(.plain)
        .foregroundStyle(SloemStyle.ink)
        .frame(width: 44, height: 44, alignment: .leading)
    }
}

struct TasteButton: View {
    let title: String
    let subtitle: String
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            VStack(alignment: .leading, spacing: 5) {
                Text(title)
                    .font(.system(.title2, design: .serif, weight: .semibold))
                    .foregroundStyle(SloemStyle.ink)
                Text(subtitle)
                    .font(.callout)
                    .foregroundStyle(SloemStyle.muted)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(22)
            .background(.white.opacity(0.9), in: RoundedRectangle(cornerRadius: 12))
            .overlay {
                RoundedRectangle(cornerRadius: 12)
                    .stroke(SloemStyle.border)
            }
        }
        .buttonStyle(.plain)
    }
}

struct PoemSampleCard: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Today")
                .font(.caption2.weight(.bold))
                .textCase(.uppercase)
                .tracking(1.8)
                .foregroundStyle(SloemStyle.faint)
            Text("The Road Not Taken")
                .font(.system(.title3, design: .serif, weight: .semibold))
            Text("Robert Frost")
                .font(.caption)
                .foregroundStyle(SloemStyle.muted)
            Text("Two roads diverged in a yellow wood,\nAnd sorry I could not travel both")
                .font(.system(.callout, design: .serif))
                .italic()
                .lineSpacing(4)
                .padding(.leading, 12)
                .overlay(alignment: .leading) {
                    Rectangle().fill(SloemStyle.amber).frame(width: 3)
                }
        }
        .frame(width: 250, alignment: .leading)
        .padding(22)
        .background(.white, in: RoundedRectangle(cornerRadius: 12))
        .shadow(color: .black.opacity(0.08), radius: 18, y: 10)
    }
}

struct RavenMark: View {
    let size: CGFloat

    var body: some View {
        ZStack {
            Image(systemName: "bird")
                .font(.system(size: size, weight: .light))
                .foregroundStyle(SloemStyle.ink)
        }
        .accessibilityHidden(true)
    }
}

enum SloemStyle {
    static let background = Color(red: 0.96, green: 0.94, blue: 0.90)
    static let surface = Color(red: 0.93, green: 0.91, blue: 0.87)
    static let ink = Color(red: 0.10, green: 0.09, blue: 0.08)
    static let accent = Color(red: 0.18, green: 0.29, blue: 0.24)
    static let amber = Color(red: 0.79, green: 0.66, blue: 0.43)
    static let muted = Color(red: 0.42, green: 0.37, blue: 0.34)
    static let faint = Color(red: 0.61, green: 0.56, blue: 0.52)
    static let border = Color.black.opacity(0.07)
}

extension View {
    @ViewBuilder
    func hideIOSNavigationBar() -> some View {
        #if os(iOS)
        self.toolbar(.hidden, for: .navigationBar)
        #else
        self
        #endif
    }

    @ViewBuilder
    func largeNavigationTitleDisplayMode() -> some View {
        #if os(iOS)
        self.navigationBarTitleDisplayMode(.large)
        #else
        self
        #endif
    }
}
