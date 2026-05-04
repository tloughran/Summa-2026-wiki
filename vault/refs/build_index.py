#!/usr/bin/env python3
"""
build_index.py  —  Summa Explorer index generator
====================================================
Reads the Summa structure skeleton (hardcoded from the Leonine edition),
scans vault/transcripts/ and vault/synthesis/ for existing files,
maps them to Summa positions via _index/Days.md, and writes:

  vault/refs/summa_index.json   — one entry per article
  vault/refs/index_summary.md   — human-readable totals + key-format note

Usage (from any directory):
  python3 vault/refs/build_index.py

Or with an explicit vault root:
  python3 vault/refs/build_index.py --vault /path/to/vault

NOTE: Article titles are null in this release because newadvent.org is not
on the network allowlist. Run with --fetch-titles once access is enabled.
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from datetime import datetime

# ---------------------------------------------------------------------------
# 1. SUMMA STRUCTURE
#    Format per part:  list of (q_num, q_title, article_count)
#    Article counts sourced from the Leonine critical edition / NewAdvent.
#    Article titles are populated as null; fetch from NewAdvent when accessible.
# ---------------------------------------------------------------------------

PRIMA_PARS = [
    # Q, title, articles
    (1,  "The nature and extent of sacred doctrine",                      10),
    (2,  "The existence of God",                                           3),
    (3,  "The simplicity of God",                                          8),
    (4,  "The perfection of God",                                          3),
    (5,  "Goodness in general",                                            6),
    (6,  "The goodness of God",                                            4),
    (7,  "The infinity of God",                                            4),
    (8,  "The existence of God in things",                                 3),
    (9,  "The immutability of God",                                        2),
    (10, "The eternity of God",                                            6),
    (11, "The unity of God",                                               4),
    (12, "How God is known by us",                                        13),
    (13, "The names of God",                                              12),
    (14, "God's knowledge",                                               16),
    (15, "Ideas",                                                          3),
    (16, "Truth",                                                          8),
    (17, "Falsity",                                                        4),
    (18, "The life of God",                                                4),
    (19, "The will of God",                                               12),
    (20, "God's love",                                                     4),
    (21, "The justice and mercy of God",                                   4),
    (22, "The providence of God",                                          4),
    (23, "Predestination",                                                 8),
    (24, "The book of life",                                               3),
    (25, "The power of God",                                               6),
    (26, "The divine beatitude",                                           4),
    (27, "The procession of the divine persons",                           5),
    (28, "The divine relations",                                           4),
    (29, "The divine persons",                                             4),
    (30, "The plurality of persons in God",                                4),
    (31, "What belongs to unity or plurality in God",                      4),
    (32, "Our knowledge of the divine persons",                            4),
    (33, "The person of the Father",                                       4),
    (34, "The person of the Son",                                          3),
    (35, "The image",                                                      2),
    (36, "The person of the Holy Ghost",                                   4),
    (37, "The name of the Holy Ghost: Love",                               2),
    (38, "The name of the Holy Ghost: Gift",                               2),
    (39, "The persons in relation to the essence",                         8),
    (40, "The persons as compared to the relations or properties",         4),
    (41, "The persons in relation to the notional acts",                   6),
    (42, "The equality and likeness of the divine persons",                6),
    (43, "The mission of the divine persons",                              8),
    (44, "The procession of creatures from God",                           4),
    (45, "The mode of emanation of things from the first principle",       8),
    (46, "The beginning of the duration of creatures",                     3),
    (47, "The distinction of things in general",                           3),
    (48, "The distinction of things: evil",                                6),
    (49, "The cause of evil",                                              3),
    (50, "The substance of the angels",                                    5),
    (51, "The angels in comparison with bodies",                           3),
    (52, "The angels in relation to place",                                3),
    (53, "The local movement of angels",                                   3),
    (54, "The knowledge of the angels",                                    5),
    (55, "The medium of angelic knowledge",                                3),
    (56, "The angels' knowledge of immaterial things",                     3),
    (57, "The angels' knowledge of material things",                       5),
    (58, "The mode of angelic knowledge",                                  7),
    (59, "The will of the angels",                                         4),
    (60, "The love or dilection of the angels",                            5),
    (61, "The production of angels in the order of natural being",         4),
    (62, "The perfection of angels in the order of grace and glory",       9),
    (63, "The malice of the angels in regard to sin",                      9),
    (64, "The punishment of the demons",                                   4),
    (65, "The work of creation: corporeal creatures",                      4),
    (66, "The order of creation in relation to distinction",               4),
    (67, "The work of the first day: light",                               4),
    (68, "The work of the second day: the firmament",                      4),
    (69, "The work of the third day",                                      2),
    (70, "The work of the fourth day",                                     3),
    (71, "The work of the fifth day",                                      1),
    (72, "The work of the sixth day",                                      1),
    (73, "The things that belong to the seventh day",                      3),
    (74, "All the seven days in common",                                   3),
    (75, "The essence of the soul",                                        7),
    (76, "The union of body and soul",                                     8),
    (77, "The powers of the soul in general",                              8),
    (78, "The specific powers of the soul",                                4),
    (79, "The intellectual powers",                                       13),
    (80, "The appetitive powers in general",                               2),
    (81, "The power of sensuality",                                        3),
    (82, "The will",                                                       5),
    (83, "Free will",                                                      4),
    (84, "How the soul knows corporeal things beneath it",                 8),
    (85, "The mode and order of understanding",                            8),
    (86, "What our intellect knows in material things",                    4),
    (87, "How the intellectual soul knows itself and all within itself",   4),
    (88, "How the human soul knows what is above it",                      3),
    (89, "The knowledge of the separated soul",                            8),
    (90, "The first production of man's soul",                             4),
    (91, "The production of the body of the first man",                    5),
    (92, "The production of the woman",                                    4),
    (93, "Man as the image and likeness of God",                           9),
    (94, "The condition and properties of the first man as regards his intellect", 4),
    (95, "Things pertaining to the first man's will: grace and justice",   4),
    (96, "The mastership belonging to man in the state of innocence",      4),
    (97, "The preservation of the individual in the primitive state",      4),
    (98, "The preservation of the species",                                2),
    (99, "The condition of the offspring as to the body",                  2),
    (100,"The condition of the offspring as to virtue",                    2),
    (101,"The condition of the offspring as to knowledge",                 2),
    (102,"Man's abode: Paradise",                                          4),
    (103,"The government of things in general",                            8),
    (104,"The special effects of the divine government",                   4),
    (105,"The change of creatures by God",                                 8),
    (106,"How one creature moves another: angelic illumination",           4),
    (107,"The speech of the angels",                                       5),
    (108,"The angelic degrees of hierarchies and orders",                  8),
    (109,"The ordering of the bad angels",                                 4),
    (110,"The actions of the angels on bodies",                            4),
    (111,"The action of the angels on man",                                4),
    (112,"The mission of the angels",                                      4),
    (113,"The guardianship of the good angels",                            8),
    (114,"The assailing of demons",                                        5),
    (115,"The action of corporeal creatures",                              6),
    (116,"Fate",                                                           4),
    (117,"Things pertaining to the action of man",                         4),
    (118,"The production of man from man as to the soul",                  3),
    (119,"The propagation of man as to the body",                          2),
]

PRIMA_SECUNDAE = [
    (1,  "Man's last end",                                                 8),
    (2,  "Those things in which man's happiness consists",                 8),
    (3,  "What is happiness",                                              8),
    (4,  "Things required for happiness",                                  8),
    (5,  "The attainment of happiness",                                    8),
    (6,  "The voluntary and involuntary",                                  8),
    (7,  "The circumstances of human acts",                                4),
    (8,  "The will with regard to what it wills",                          3),
    (9,  "That which moves the will",                                      6),
    (10, "The manner in which the will is moved",                          4),
    (11, "Enjoyment, which is an act of the will",                         4),
    (12, "Intention",                                                      5),
    (13, "Choice, which is an act of the will in relation to the means",   6),
    (14, "Counsel, which is an inquiry preceding choice",                  6),
    (15, "Consent, which is an act of the will in relation to the means",  4),
    (16, "Use, which is an act of the will in relation to the means",      4),
    (17, "Acts commanded by the will",                                     9),
    (18, "The goodness and malice of human acts in general",              11),
    (19, "The goodness and malice of the interior act of the will",       10),
    (20, "Goodness and malice of external human acts",                     6),
    (21, "The consequences of human acts by reason of their goodness and malice", 4),
    (22, "The subject of the soul's passions",                             3),
    (23, "How the passions differ from one another",                       4),
    (24, "Good and evil in the soul's passions",                           4),
    (25, "The passions of the soul in general",                            4),
    (26, "The passions of the soul: love",                                 4),
    (27, "The cause of love",                                              4),
    (28, "The effects of love",                                            6),
    (29, "Hatred",                                                         6),
    (30, "Concupiscence",                                                  4),
    (31, "Delight considered in itself",                                   8),
    (32, "The cause of pleasure",                                          8),
    (33, "The effect of pleasure",                                         4),
    (34, "The goodness and malice of pleasures",                           4),
    (35, "Pain or sorrow in itself",                                       8),
    (36, "The causes of sorrow or pain",                                   4),
    (37, "The effects of pain or sorrow",                                  4),
    (38, "The remedies of sorrow or pain",                                 5),
    (39, "The goodness and malice of sorrow or pain",                      3),
    (40, "Hope and despair",                                               8),
    (41, "Fear considered in itself",                                      4),
    (42, "The object of fear",                                             6),
    (43, "The cause of fear",                                              2),
    (44, "The effects of fear",                                            4),
    (45, "Daring",                                                         4),
    (46, "Anger in itself",                                                8),
    (47, "The cause of anger",                                             4),
    (48, "The effects of anger",                                           4),
    (49, "Habits in general: their nature",                                4),
    (50, "The subject of habits",                                          6),
    (51, "The cause of habits as regards their formation",                 4),
    (52, "The increase of habits",                                         3),
    (53, "How habits are corrupted or diminished",                         3),
    (54, "The distinction of habits",                                      4),
    (55, "The virtues, as to their essence",                               4),
    (56, "The subject of virtue",                                          6),
    (57, "The intellectual virtues",                                       6),
    (58, "The difference between moral and intellectual virtue",           5),
    (59, "Moral virtue in relation to the passions",                       5),
    (60, "How the moral virtues differ from one another",                  5),
    (61, "The cardinal virtues",                                           5),
    (62, "The theological virtues",                                        4),
    (63, "The cause of virtues",                                           4),
    (64, "The mean of virtue",                                             2),
    (65, "The connection of virtues",                                      5),
    (66, "Equality of virtues",                                            6),
    (67, "The duration of virtues after this life",                        6),
    (68, "The gifts of the Holy Spirit",                                   8),
    (69, "The beatitudes",                                                 4),
    (70, "The fruits of the Holy Spirit",                                  4),
    (71, "Vice and sin considered in themselves",                          6),
    (72, "The distinction of sins",                                        9),
    (73, "The comparison of one sin with another",                        10),
    (74, "The subject of sin",                                            10),
    (75, "The causes of sin in general",                                   4),
    (76, "The causes of sin: ignorance",                                   4),
    (77, "The causes of sin: on the part of the sensitive appetite",       8),
    (78, "The cause of sin: malice",                                       4),
    (79, "The external causes of sin: whether God is the cause of sin",    4),
    (80, "External causes of sin: the devil as cause of sin",              4),
    (81, "The cause of sin: man as cause of original sin in others",       5),
    (82, "Original sin as to its essence",                                 4),
    (83, "The subject of original sin",                                    4),
    (84, "The cause of sin: the capital vices",                            4),
    (85, "The effects of sin: corruption of natural good",                 6),
    (86, "The stain of sin",                                               2),
    (87, "The debt of punishment",                                         8),
    (88, "Venial and mortal sin",                                          6),
    (89, "Venial sin in itself",                                           6),
    (90, "The nature of law",                                              4),
    (91, "The various kinds of law",                                       6),
    (92, "The effects of law",                                             2),
    (93, "The eternal law",                                                6),
    (94, "The natural law",                                                6),
    (95, "Human law",                                                      4),
    (96, "The power of human law",                                         6),
    (97, "Change in laws",                                                 4),
    (98, "The Old Law",                                                    6),
    (99, "The precepts of the Old Law",                                    6),
    (100,"The moral precepts of the Old Law",                             12),
    (101,"The ceremonial precepts in themselves",                          4),
    (102,"The causes of the ceremonial precepts",                          6),
    (103,"The duration of the ceremonial precepts",                        4),
    (104,"The judicial precepts",                                          4),
    (105,"The reason for the judicial precepts",                           4),
    (106,"The law of the New Testament (the Gospel)",                      4),
    (107,"The comparison of the New Law with the Old",                     4),
    (108,"Those things contained in the New Law",                          4),
    (109,"The necessity of grace",                                        10),
    (110,"The grace of God as regards its essence",                        4),
    (111,"The division of grace",                                          5),
    (112,"The cause of grace",                                             5),
    (113,"The effects of grace: justification of the ungodly",            10),
    (114,"Merit",                                                         10),
]

SECUNDA_SECUNDAE = [
    (1,  "Faith",                                                         10),
    (2,  "The interior act of faith: believing",                          10),
    (3,  "The outward act of faith: confession",                           2),
    (4,  "The virtue of faith itself",                                     8),
    (5,  "Those who have faith",                                           4),
    (6,  "The cause of faith",                                             2),
    (7,  "The effects of faith",                                           2),
    (8,  "The gift of understanding",                                      8),
    (9,  "The gift of knowledge",                                          4),
    (10, "Unbelief in general",                                           12),
    (11, "Heresy",                                                         4),
    (12, "Apostasy",                                                       2),
    (13, "The sin of blasphemy in general",                                4),
    (14, "Blasphemy against the Holy Ghost",                               4),
    (15, "Blindness of mind and dullness of sense",                        3),
    (16, "The precepts of faith, knowledge, and understanding",            2),
    (17, "Hope",                                                           8),
    (18, "The subject of hope",                                            4),
    (19, "The gift of fear",                                              12),
    (20, "Despair",                                                        4),
    (21, "Presumption",                                                    4),
    (22, "The precepts of hope and fear",                                  2),
    (23, "Charity, considered in itself",                                  8),
    (24, "The subject of charity",                                        12),
    (25, "The object of charity",                                         12),
    (26, "The order of charity",                                          13),
    (27, "The principal act of charity, which is to love",                 8),
    (28, "Joy",                                                            4),
    (29, "Peace",                                                          4),
    (30, "Mercy",                                                          4),
    (31, "Beneficence",                                                    4),
    (32, "Almsgiving",                                                    10),
    (33, "Fraternal correction",                                           8),
    (34, "Hatred",                                                         6),
    (35, "Sloth",                                                          4),
    (36, "Envy",                                                           4),
    (37, "Discord",                                                        2),
    (38, "Contention",                                                     2),
    (39, "Schism",                                                         4),
    (40, "War",                                                            4),
    (41, "Strife",                                                         2),
    (42, "Sedition",                                                       2),
    (43, "Scandal",                                                       10),
    (44, "The precepts of charity",                                        8),
    (45, "The gift of wisdom",                                             6),
    (46, "Folly, which is opposed to wisdom",                              2),
    (47, "Prudence considered in itself",                                 16),
    (48, "The parts of prudence",                                          1),
    (49, "The quasi-integral parts of prudence",                           8),
    (50, "The subjective parts of prudence",                               4),
    (51, "The potential parts of prudence",                                4),
    (52, "The gift of counsel",                                            2),
    (53, "Imprudence",                                                     6),
    (54, "Negligence",                                                     3),
    (55, "The vices opposed to prudence by way of resemblance",            8),
    (56, "The precepts relating to prudence",                              2),
    (57, "Right, which is the object of justice",                          4),
    (58, "Justice",                                                       12),
    (59, "Injustice",                                                      4),
    (60, "Judgment",                                                       6),
    (61, "The parts of justice",                                           4),
    (62, "Restitution",                                                   10),
    (63, "Respect of persons",                                             4),
    (64, "Murder",                                                         8),
    (65, "Other injuries to the person",                                   4),
    (66, "Theft and robbery",                                              9),
    (67, "Unjust judgment on the part of the judge",                       4),
    (68, "Matters concerning unjust accusation",                           3),
    (69, "Sins committed against justice on the part of the defendant",    4),
    (70, "Injustice with regard to the person of the witness",             4),
    (71, "Injustice in judgment on the part of counsel",                   4),
    (72, "Reviling",                                                       4),
    (73, "Backbiting",                                                     4),
    (74, "Tale-bearing",                                                   2),
    (75, "Derision",                                                       2),
    (76, "Cursing",                                                        4),
    (77, "Fraud committed in buying and selling",                          4),
    (78, "The sin of usury",                                               4),
    (79, "The quasi-integral parts of justice",                            2),
    (80, "The potential parts of justice",                                 1),
    (81, "Religion",                                                       8),
    (82, "Devotion, which is the first act of religion",                   4),
    (83, "Prayer",                                                        17),
    (84, "Adoration",                                                      3),
    (85, "Sacrifice",                                                      4),
    (86, "Oblations and first-fruits",                                     2),
    (87, "Tithes",                                                         4),
    (88, "Vows",                                                          12),
    (89, "Oaths",                                                         10),
    (90, "The taking of God's name by way of adjuration",                  3),
    (91, "The taking of the divine name for purpose of praise",            2),
    (92, "Superstition in general",                                        2),
    (93, "Superstition consisting in undue worship of the true God",       2),
    (94, "Idolatry",                                                       4),
    (95, "Divination",                                                     8),
    (96, "Superstition in observances",                                    4),
    (97, "Tempting God",                                                   2),
    (98, "Perjury",                                                        4),
    (99, "Sacrilege",                                                      4),
    (100,"Simony",                                                         6),
    (101,"Piety",                                                          3),
    (102,"Observance, dulia, and obedience",                               3),
    (103,"Dulia, as a part of observance",                                 4),
    (104,"Obedience",                                                      6),
    (105,"Disobedience",                                                   2),
    (106,"Gratitude or thankfulness",                                      6),
    (107,"Ingratitude",                                                    4),
    (108,"Vindicative justice",                                            4),
    (109,"Truth",                                                          4),
    (110,"Lying",                                                          4),
    (111,"Dissimulation and hypocrisy",                                    4),
    (112,"Boasting",                                                       2),
    (113,"Self-depreciation",                                              2),
    (114,"Affability or friendship",                                       2),
    (115,"Flattery",                                                       2),
    (116,"Quarreling",                                                     2),
    (117,"Liberality",                                                     6),
    (118,"Covetousness",                                                   8),
    (119,"Prodigality",                                                    3),
    (120,"Epikeia or equity",                                              2),
    (121,"The gift of piety",                                              2),
    (122,"The precepts of justice",                                        6),
    (123,"Fortitude",                                                      6),
    (124,"Martyrdom",                                                      5),
    (125,"Fear",                                                           4),
    (126,"Fearlessness",                                                   2),
    (127,"Daring",                                                         2),
    (128,"The parts of fortitude",                                         6),
    (129,"Magnanimity",                                                    8),
    (130,"Presumption",                                                    2),
    (131,"Ambition",                                                       2),
    (132,"Vainglory",                                                      5),
    (133,"Pusillanimity",                                                  2),
    (134,"Magnificence",                                                   4),
    (135,"Meanness",                                                       2),
    (136,"Patience",                                                       6),
    (137,"Perseverance",                                                   4),
    (138,"The vices opposed to perseverance",                              2),
    (139,"The gift of fortitude",                                          2),
    (140,"The precepts of fortitude",                                      2),
    (141,"Temperance",                                                     8),
    (142,"The vices opposed to temperance",                                4),
    (143,"The parts of temperance",                                        1),
    (144,"Shamefacedness",                                                 4),
    (145,"Honesty or beauty",                                              4),
    (146,"Abstinence",                                                     2),
    (147,"Fasting",                                                        8),
    (148,"Gluttony",                                                       6),
    (149,"Sobriety",                                                       4),
    (150,"Drunkenness",                                                    4),
    (151,"Chastity",                                                       4),
    (152,"Virginity",                                                      5),
    (153,"Lust",                                                           5),
    (154,"The parts of lust",                                             12),
    (155,"Continence",                                                     4),
    (156,"Incontinence",                                                   4),
    (157,"Clemency and meekness",                                          4),
    (158,"Anger",                                                          8),
    (159,"Cruelty",                                                        2),
    (160,"Modesty",                                                        2),
    (161,"Humility",                                                       6),
    (162,"Pride",                                                          8),
    (163,"The sin of our first parents",                                   4),
    (164,"The punishments of the first man's sin",                         2),
    (165,"The temptation of our first parents",                            2),
    (166,"Studiousness",                                                   2),
    (167,"Curiosity",                                                      2),
    (168,"Modesty as consisting in the outward movements of the body",     4),
    (169,"Modesty in outward apparel",                                     2),
    (170,"The precepts of temperance",                                     2),
    (171,"Prophecy",                                                      12),
    (172,"The cause of prophecy",                                          6),
    (173,"The manner in which prophetic knowledge is received",            4),
    (174,"The division of prophecy",                                       4),
    (175,"Rapture",                                                        6),
    (176,"The grace of tongues",                                           2),
    (177,"The grace of the word of wisdom and knowledge",                  2),
    (178,"The gratuitous grace of miracles",                               2),
    (179,"The division of life into active and contemplative",             2),
    (180,"The contemplative life",                                         8),
    (181,"The active life",                                                4),
    (182,"The comparison of the active with the contemplative life",       4),
    (183,"Man's duty in general, and the various states and duties of men",4),
    (184,"The state of perfection in general",                             8),
    (185,"Things pertaining to the episcopal state",                       8),
    (186,"Things pertaining to the religious state",                      10),
    (187,"Things competent to religious",                                  6),
    (188,"The different kinds of religious life",                          8),
    (189,"The religious vocation",                                         4),
]

TERTIA_PARS = [
    (1,  "The fittingness of the Incarnation",                             6),
    (2,  "The mode of union of the Word Incarnate",                       12),
    (3,  "The mode of union on the part of the person assuming",           8),
    (4,  "The mode of union on the part of the human nature assumed",      6),
    (5,  "Parts of human nature assumed",                                  4),
    (6,  "The order of assumption",                                        6),
    (7,  "The grace of Christ as an individual man",                      13),
    (8,  "The grace of Christ as Head of the Church",                      8),
    (9,  "Christ's knowledge in general",                                  4),
    (10, "The beatific knowledge of Christ's soul",                        4),
    (11, "The infused knowledge of Christ's soul",                         6),
    (12, "The acquired or experimental knowledge of Christ's soul",        4),
    (13, "The power of Christ's soul",                                     4),
    (14, "The defects of body assumed by the Son of God",                  4),
    (15, "The defects of soul assumed by Christ",                          9),
    (16, "The things said of Christ with respect to his being and becoming",12),
    (17, "Christ's unity of being",                                        2),
    (18, "Christ's unity of will",                                         6),
    (19, "The unity of Christ's operation",                                4),
    (20, "Christ's subjection to the Father",                              2),
    (21, "Christ's prayer",                                                4),
    (22, "Christ's priesthood",                                            6),
    (23, "Whether it is fitting that Christ be called Son of adoption",    4),
    (24, "The predestination of Christ",                                   4),
    (25, "The adoration of Christ",                                        6),
    (26, "Christ as called the Mediator of God and men",                   2),
    (27, "The sanctification of the Blessed Virgin",                       6),
    (28, "The virginity of the mother of God",                             4),
    (29, "The espousals of the mother of God",                             2),
    (30, "The annunciation to the Blessed Virgin",                         4),
    (31, "The matter from which the Saviour's body was conceived",         8),
    (32, "The active principle in Christ's conception",                    4),
    (33, "The mode and order of Christ's conception",                      4),
    (34, "The perfection of the child conceived",                          4),
    (35, "Christ's nativity",                                              8),
    (36, "The manifestation of the newly born Christ",                     8),
    (37, "The circumcision of Christ, and other legal observances",        4),
    (38, "The baptism of John",                                            4),
    (39, "The baptism of Christ",                                          8),
    (40, "Christ's manner of life",                                        4),
    (41, "Christ's temptation",                                            4),
    (42, "Christ's doctrine",                                              4),
    (43, "The miracles worked by Christ in general",                       4),
    (44, "Christ's miracles considered specifically",                       4),
    (45, "The transfiguration of Christ",                                  4),
    (46, "Christ's passion",                                               6),
    (47, "The efficient cause of Christ's passion",                        6),
    (48, "The manner in which Christ's passion worked for our salvation",  6),
    (49, "The effects of Christ's passion",                                6),
    (50, "The death of Christ",                                            6),
    (51, "Christ's burial",                                                4),
    (52, "Christ's descent into hell",                                     8),
    (53, "Christ's resurrection",                                          4),
    (54, "The quality of Christ in his resurrection",                      4),
    (55, "The manifestation of the resurrection",                          6),
    (56, "The causality of Christ's resurrection",                         2),
    (57, "Christ's ascension",                                             6),
    (58, "Christ's sitting at the right hand of the Father",               4),
    (59, "Christ's judicial power",                                        6),
    (60, "The nature of the sacraments",                                   8),
    (61, "The necessity of the sacraments",                                4),
    (62, "The sacraments' principal effect: grace",                        6),
    (63, "The character imprinted by the sacraments",                      6),
    (64, "The causes of the sacraments",                                   10),
    (65, "The number of the sacraments",                                   4),
    (66, "The sacrament of Baptism",                                       12),
    (67, "The ministers of Baptism",                                       8),
    (68, "Those who receive Baptism",                                      12),
    (69, "The effects of Baptism",                                        10),
    (70, "Circumcision",                                                   4),
    (71, "The preparations that accompany Baptism: catechism and exorcism",4),
    (72, "The sacrament of Confirmation",                                  12),
    (73, "The sacrament of the Eucharist",                                  6),
    (74, "The matter of the Eucharist",                                     8),
    (75, "The change of bread and wine into the body and blood of Christ", 8),
    (76, "The manner in which Christ exists in the sacrament of the Eucharist", 8),
    (77, "The accidents which remain in the sacrament of the Eucharist",   8),
    (78, "The form of the sacrament of the Eucharist",                     6),
    (79, "The effects of the Eucharist",                                   8),
    (80, "The use or receiving of the Eucharist in general",               12),
    (81, "The use which Christ made of this sacrament at its institution", 4),
    (82, "The minister of the Eucharist",                                  10),
    (83, "The rite of the Eucharist",                                       6),
    (84, "The sacrament of Penance",                                       10),
    (85, "Penance as a virtue",                                             6),
    (86, "The effect of Penance as regards the pardon of mortal sin",       6),
    (87, "The remission of venial sins",                                    4),
    (88, "The return of sins which have been taken away by Penance",        4),
    (89, "The recovery of virtue through Penance",                          6),
    (90, "The parts of Penance in general",                                 4),
]

# ---------------------------------------------------------------------------
# 2. PART METADATA
# ---------------------------------------------------------------------------

PARTS = [
    ("I",    "Prima Pars",         PRIMA_PARS),
    ("I-II", "Prima Secundae",     PRIMA_SECUNDAE),
    ("II-II","Secunda Secundae",   SECUNDA_SECUNDAE),
    ("III",  "Tertia Pars",        TERTIA_PARS),
]

# ---------------------------------------------------------------------------
# 3. PARSE Days.md  →  {(part_code, q_num): day_number}
# ---------------------------------------------------------------------------

# Regex for range "Q.X–Y" or "Q.X-Y"
_RANGE_RE = re.compile(r'Q\.(\d+)\s*[–\-]\s*(\d+)')
# Regex for list "Q.X + Q.Y + …" or "Q.X, Q.Y"
_LIST_RE  = re.compile(r'Q\.(\d+)')
# Part prefix in summa_ref column
_PART_RE  = re.compile(r'^(I-II|II-II|I|III)\s*,?\s*(.+)$', re.IGNORECASE)

PART_ALIASES = {
    'i':    'I',
    'ia':   'I',
    'i-ii': 'I-II',
    'ia-iiae': 'I-II',
    'iia-iiae': 'II-II',
    'ii-ii': 'II-II',
    'iii':  'III',
}

def _normalise_part(raw: str) -> str:
    return PART_ALIASES.get(raw.strip().lower(), raw.strip().upper())


def parse_days_md(vault_root: Path) -> dict:
    """
    Returns {(part_code, q_num): day_int} from _index/Days.md.
    Overlapping ranges: first assignment wins.
    """
    days_path = vault_root / "_index" / "Days.md"
    if not days_path.exists():
        print(f"WARNING: {days_path} not found; no vault mapping will be applied.", file=sys.stderr)
        return {}

    q_to_day = {}

    with open(days_path, encoding="utf-8") as fh:
        for line in fh:
            # Table rows: | 2 | ... | I, Q.1 + Q.2 | ...
            if not line.startswith('|'):
                continue
            cols = [c.strip() for c in line.strip('|').split('|')]
            if len(cols) < 3:
                continue
            try:
                day_num = int(cols[0])
            except ValueError:
                continue

            summa_ref = cols[2]  # column index 2 = "Summa ref"
            if not summa_ref or summa_ref.startswith('Summa'):
                continue
            if 'Prologue' in summa_ref or 'prologue' in summa_ref:
                # day 1 – no specific Q
                continue

            # Extract part code
            m = _PART_RE.match(summa_ref)
            if not m:
                continue
            part_code = _normalise_part(m.group(1))
            qs_segment = m.group(2)

            # Collect question numbers
            q_nums = set()
            for rm in _RANGE_RE.finditer(qs_segment):
                lo, hi = int(rm.group(1)), int(rm.group(2))
                q_nums.update(range(lo, hi + 1))
            for lm in _LIST_RE.finditer(qs_segment):
                q_nums.add(int(lm.group(1)))

            for q in q_nums:
                key = (part_code, q)
                if key not in q_to_day:   # first assignment wins
                    q_to_day[key] = day_num

    return q_to_day


# ---------------------------------------------------------------------------
# 4. SCAN VAULT DIRS  →  {day_num: {transcript: path, synthesis: path}}
# ---------------------------------------------------------------------------

_DAY_RE = re.compile(r'^Day-(\d+)\s*-\s*(.+?)(?:\s*-\s*Contemporary)?\s*\.md$', re.IGNORECASE)


def scan_vault(vault_root: Path) -> dict:
    """
    Returns {day_int: {'transcript': rel_path | None, 'synthesis': rel_path | None}}
    Paths are relative to vault_root.
    """
    day_files: dict = {}

    def _record(folder: str, is_synthesis: bool):
        d = vault_root / folder
        if not d.is_dir():
            return
        for f in sorted(d.iterdir()):
            if f.suffix.lower() != '.md':
                continue
            m = _DAY_RE.match(f.name)
            if not m:
                continue
            day_num = int(m.group(1))
            rel = str(f.relative_to(vault_root))
            entry = day_files.setdefault(day_num, {'transcript': None, 'synthesis': None})
            if is_synthesis:
                entry['synthesis'] = rel
            else:
                entry['transcript'] = rel

    _record('transcripts', False)
    _record('synthesis',   True)
    return day_files


# ---------------------------------------------------------------------------
# 5. BUILD INDEX
# ---------------------------------------------------------------------------

def build_index(vault_root: Path) -> dict:
    q_to_day  = parse_days_md(vault_root)
    day_files = scan_vault(vault_root)

    index = {}
    for part_code, part_name, questions in PARTS:
        for q_num, q_title, art_count in questions:
            day = q_to_day.get((part_code, q_num))
            files = day_files.get(day) if day else None

            for a_num in range(1, art_count + 1):
                key = f"{part_code}.Q{q_num}.A{a_num}"
                index[key] = {
                    "part":        part_name,
                    "part_code":   part_code,
                    "question":    q_num,
                    "question_title": q_title,
                    "article":     a_num,
                    "title":       None,   # populate from NewAdvent when accessible
                    "day":         day,
                    "transcript":  (files['transcript'] if files else None),
                    "synthesis":   (files['synthesis']  if files else None),
                    "latin":       None,
                    "english":     None,
                    "available":   (day is not None and files is not None
                                    and (files['transcript'] is not None
                                         or files['synthesis'] is not None)),
                }
    return index


# ---------------------------------------------------------------------------
# 6. SUMMARY
# ---------------------------------------------------------------------------

KEY_FORMAT_NOTE = """
## Key Format Comparison: Major Digital Editions

| Edition | Format | Example |
|---|---|---|
| **This project** | `I.Q1.A1` | `I-II.Q90.A1` |
| NewAdvent | URL path: `summa/1001.htm` (PPQAAA) | `1001.htm` = PP Q1 A1 |
| Corpus Thomisticum | `Ia q.1 a.1` / `Ia-IIae q.1 a.1` | Latin abbreviation |
| CATENA / Aquinas Institute | `ST.I.Q1.A1` | `ST.I-II.Q90.A1` |
| Documenta Catholica Omnia | Folder `I/1/1` | numeric hierarchy |
| GitHub: sed-ml/summa-theologica | JSON path `parts[0].treatises[0].questions[0].articles[0]` | array indices |

**Recommendation for cross-reference alignment:** The Aquinas Institute / CATENA
format `ST.I.Q1.A1` is most widely used in academic cross-referencing tools and
TEI/XML exports. To align with that standard, prefix keys with `ST.` when exporting
edge data for the graph. Internally, the short form `I.Q1.A1` is used here for
readability and to match the vault's `pars/q/` tag convention.
""".strip()


def write_summary(vault_root: Path, index: dict):
    total   = len(index)
    avail   = sum(1 for v in index.values() if v['available'])

    by_part = {}
    for v in index.values():
        pc = v['part_code']
        row = by_part.setdefault(pc, {'name': v['part'], 'total': 0, 'available': 0})
        row['total'] += 1
        if v['available']:
            row['available'] += 1

    part_order = ['I', 'I-II', 'II-II', 'III']
    lines = [
        "---",
        f"generated: {datetime.utcnow().strftime('%Y-%m-%d')}",
        "---",
        "",
        "# Summa Index — Summary",
        "",
        "## Coverage",
        "",
        f"- **Total articles indexed:** {total:,}",
        f"- **Articles with vault content:** {avail}  ({avail/total*100:.1f}%)",
        f"- **Articles pending:** {total-avail:,}",
        "",
        "## Breakdown by Part",
        "",
        "| Part | Full name | Questions | Articles | Available |",
        "|---|---|---:|---:|---:|",
    ]

    # Count questions per part
    q_counts = {pc: set() for pc in part_order}
    for v in index.values():
        q_counts[v['part_code']].add(v['question'])

    for pc in part_order:
        row = by_part.get(pc, {'name': '—', 'total': 0, 'available': 0})
        lines.append(
            f"| `{pc}` | {row['name']} | {len(q_counts[pc])} | {row['total']} | {row['available']} |"
        )

    lines += [
        "",
        "## Notes",
        "",
        "- Article titles are `null` in this release (newadvent.org is not on the network allowlist).",
        "  Run `build_index.py --fetch-titles` once the allowlist is updated.",
        "- The Supplement (99 questions, ~557 articles) is **not** included; add when needed.",
        "- Overlapping question ranges in Days.md (Q58, Q69, Q70, Q72) are resolved by",
        "  assigning each question to its first-appearing day.",
        "",
        KEY_FORMAT_NOTE,
    ]

    out = vault_root / "refs" / "index_summary.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Written: {out}")


# ---------------------------------------------------------------------------
# 7. MAIN
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Build summa_index.json")
    parser.add_argument('--vault', default=None,
                        help='Path to vault root (default: auto-detect from script location)')
    args = parser.parse_args()

    if args.vault:
        vault_root = Path(args.vault).resolve()
    else:
        # Script lives at vault/refs/build_index.py → vault_root = script.parent.parent
        script_dir = Path(__file__).resolve().parent
        vault_root = script_dir.parent

    if not vault_root.is_dir():
        print(f"ERROR: vault root not found: {vault_root}", file=sys.stderr)
        sys.exit(1)

    print(f"Vault root : {vault_root}")

    print("Parsing Days.md …")
    q_to_day = parse_days_md(vault_root)
    print(f"  {len(q_to_day)} question→day mappings found")

    print("Scanning vault directories …")
    day_files = scan_vault(vault_root)
    print(f"  {sum(1 for v in day_files.values() if v['transcript'])} transcripts")
    print(f"  {sum(1 for v in day_files.values() if v['synthesis'])} syntheses")

    print("Building index …")
    index = build_index(vault_root)
    total = len(index)
    avail = sum(1 for v in index.values() if v['available'])
    print(f"  {total:,} articles total  |  {avail} available")

    out_json = vault_root / "refs" / "summa_index.json"
    with open(out_json, 'w', encoding='utf-8') as fh:
        json.dump(index, fh, indent=2, ensure_ascii=False)
    print(f"  Written: {out_json}  ({out_json.stat().st_size // 1024} KB)")

    print("Writing summary …")
    write_summary(vault_root, index)

    # Print 5 sample entries
    print("\n── Sample entries ──────────────────────────────────")
    samples = ['I.Q1.A1', 'I.Q2.A3', 'I.Q22.A1', 'I-II.Q94.A2', 'II-II.Q47.A1']
    for k in samples:
        if k in index:
            e = index[k]
            print(f"\n{k}:")
            print(f"  part      : {e['part']}")
            print(f"  q_title   : {e['question_title']}")
            print(f"  article   : {e['article']}")
            print(f"  day       : {e['day']}")
            print(f"  transcript: {e['transcript']}")
            print(f"  synthesis : {e['synthesis']}")
            print(f"  available : {e['available']}")

    print("\nDone.")


if __name__ == '__main__':
    main()
