//
//  Poem.swift
//  sloem
//
//  Created by Naoki Kanado on 04/05/2026.
//

import Foundation

struct Poem: Codable, Identifiable {
    let id: Int
    let title: String
    let author: String
    let text: String
}
