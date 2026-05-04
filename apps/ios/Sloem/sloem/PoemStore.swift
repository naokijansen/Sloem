//
//  PoemStore.swift
//  sloem
//
//  Created by Naoki Kanado on 04/05/2026.
//

import Foundation
import Observation

@Observable
class PoemStore {
    var poems: [Poem] = []
    var keptPoemIDs: [Int: Date] = [:]
    private(set) var firstPoemDate: Date

    private let firstPoemDateKey = "firstPoemDate"

    init() {
        let calendar = Calendar.current
        let today = calendar.startOfDay(for: Date())
        if let storedDate = UserDefaults.standard.object(forKey: firstPoemDateKey) as? Date {
            firstPoemDate = calendar.startOfDay(for: storedDate)
        } else {
            // Backfill the current beta state: today plus the four previous daily poems.
            firstPoemDate = calendar.date(byAdding: .day, value: -4, to: today) ?? today
            UserDefaults.standard.set(firstPoemDate, forKey: firstPoemDateKey)
        }

        loadPoems()
        loadKept()
        print("Loaded \(poems.count) poems")
    }

    var keptList: [(poem: Poem, date: Date)] {
        keptPoemIDs.compactMap { id, date in
            poems.first { $0.id == id }.map { ($0, date) }
        }.sorted { $0.date > $1.date }
    }

    func isKept(_ poem: Poem) -> Bool {
        keptPoemIDs[poem.id] != nil
    }

    func toggleKept(_ poem: Poem) {
        if keptPoemIDs[poem.id] != nil {
            keptPoemIDs.removeValue(forKey: poem.id)
        } else {
            keptPoemIDs[poem.id] = Date()
        }
        saveKept()
    }

    func hasUnlockedPoem(on date: Date) -> Bool {
        let calendar = Calendar.current
        let day = calendar.startOfDay(for: date)
        let today = calendar.startOfDay(for: Date())
        return day >= firstPoemDate && day <= today
    }

    func poem(for date: Date) -> Poem? {
        guard !poems.isEmpty else { return nil }
        let dayOfYear = Calendar.current.ordinality(of: .day, in: .year, for: date) ?? 0
        let index = ((dayOfYear % poems.count) + poems.count) % poems.count
        return poems[index]
    }

    private func loadPoems() {
        guard let url = Bundle.main.url(forResource: "sloem_poems_candidates", withExtension: "json") else {
            print("Could not find sloem_poems_candidates.json in bundle")
            return
        }
        do {
            let data = try Data(contentsOf: url)
            poems = try JSONDecoder().decode([Poem].self, from: data)
        } catch {
            print("Failed to load poems: \(error)")
        }
    }

    private func saveKept() {
        let dict = Dictionary(uniqueKeysWithValues: keptPoemIDs.map { ("\($0.key)", $0.value.timeIntervalSince1970) })
        UserDefaults.standard.set(dict, forKey: "keptPoems")
    }

    private func loadKept() {
        guard let dict = UserDefaults.standard.dictionary(forKey: "keptPoems") as? [String: Double] else { return }
        keptPoemIDs = Dictionary(uniqueKeysWithValues: dict.compactMap { key, ts -> (Int, Date)? in
            guard let id = Int(key) else { return nil }
            return (id, Date(timeIntervalSince1970: ts))
        })
    }
}
