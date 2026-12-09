import Std

namespace CanadaLaw.SemanticReview.AccessibleReference

/- Generated from accessible-evidence.json and checked by verify_accessible.py.
   Historical lookup is closed only over reviewed sections 5 and 51.
   Current indices include every direct-body numbered subsection in each XML.
   Subject labels are human classifications of the pinned section texts.
   No theorem asserts legal invalidity, unenforceability, or an operative contradiction. -/
set_option maxRecDepth 8192

structure SourceEntry where
  docId : String
  nodeId : Nat
  citation : String
  text : String
  textSha256 : String
  sourceSha256 : String

def source0 : SourceEntry := ⟨"eng:act:A-0.6", 22, "5", "The purpose of this Act is to benefit all persons, especially persons with disabilities, through the realization, within the purview of matters coming within the legislative authority of Parliament, of a Canada without barriers, on or before January 1, 2040, particularly by the identification and removal of barriers, and the prevention of new barriers, in the following areas:", "4a620abe718979c5e5b385d42a5a433fa72846b7567eb053ce5143948e9cdb6e", "a8382eac428fb6c675676b3053e06883a4ff3ab96da36b3efe51fd6c08fb3eb1"⟩
def source1 : SourceEntry := ⟨"eng:act:A-0.6", 230, "51(1)", "A regulated entity that is a Canadian carrier or a telecommunications service provider must, before the expiry of one year after the day fixed or determined by regulations made under subsection 54 (1) that apply to that regulated entity, prepare and publish, in accordance with this Act and regulations made under that subsection, an accessibility plan respecting", "59bb915a3ca351b122efed207f14eafb64fe40cf2a341b67810953c4e4d0e78c", "a8382eac428fb6c675676b3053e06883a4ff3ab96da36b3efe51fd6c08fb3eb1"⟩
def source2 : SourceEntry := ⟨"eng:act:A-0.6", 258, "54(1)(a)", "fixing or determining, for the purposes of subsection 5(1), a day in respect of a regulated entity;", "c392fdd1081db6dc317a75f87ceb857dab0d105f0f8abc29cd08d43444be30be", "a8382eac428fb6c675676b3053e06883a4ff3ab96da36b3efe51fd6c08fb3eb1"⟩
def source3 : SourceEntry := ⟨"fra:act:A-0.6", 814882, "5", "La présente loi a pour objet la transformation du Canada, dans le champ de compétence législative du Parlement, en un pays exempt d’obstacles au plus tard le 1 er janvier 2040, à l’avantage de tous, en particulier des personnes handicapées, particulièrement par la reconnaissance et l’élimination d’obstacles — ainsi que la prévention de nouveaux obstacles — dans les domaines suivants :", "db94446588d2853bab91cc8c1d9315c5e47ec86e94aa596d0e3be8c4b93a8271", "6f54b8136e6f2d0bc2f7d4e4955354cad6e6c383304eb1afc461defe6d912309"⟩
def source4 : SourceEntry := ⟨"fra:act:A-0.6", 815090, "51(1)", "Dans l’année qui suit la date fixée ou établie par règlement pris en vertu du paragraphe 54 (1) s’appliquant à son égard, toute entité réglementée qui est une entreprise canadienne ou un fournisseur de services de télécommunication prépare et publie, conformément à la présente loi et aux règlements pris en vertu de ce paragraphe, un plan sur l’accessibilité concernant :", "da8192c4a25f6b61ed3aabd69e7665aac30aa8b48ccd15f62545f27ff5b05b80", "6f54b8136e6f2d0bc2f7d4e4955354cad6e6c383304eb1afc461defe6d912309"⟩
def source5 : SourceEntry := ⟨"fra:act:A-0.6", 815118, "54(1)(a)", "fixer ou établir, pour l’application du paragraphe 51 (1), une date relativement à une entité réglementée;", "6795872e3502b427b95654cce04943e5575289a60223d0a70fb923c9092c0a8c", "6f54b8136e6f2d0bc2f7d4e4955354cad6e6c383304eb1afc461defe6d912309"⟩

def reviewedDraftSubsections : List String := ["51(1)", "51(2)", "51(3)", "51(4)", "51(5)", "51(6)", "51(7)", "51(8)"]
def currentEnglishSubsections : List String := ["5.1(1)", "5.1(2)", "7(1)", "7(2)", "7(3)", "11(1)", "11(2)", "17(1)", "17(2)", "17(3)", "21(1)", "21(2)", "23(1)", "23(2)", "23(3)", "23(4)", "27(1)", "27(2)", "29(1)", "29(2)", "29(3)", "30(1)", "30(2)", "30(3)", "30(4)", "31(1)", "31(2)", "31(3)", "32(1)", "32(2)", "36(1)", "36(2)", "38(1)", "38(2)", "39(1)", "39(2)", "39(3)", "40(1)", "40(2)", "40(3)", "40(4)", "40(5)", "42(1)", "42(2)", "42(3)", "42(4)", "42(5)", "42(6)", "42(7)", "42(8)", "42(9)", "43(1)", "43(2)", "43(3)", "44(1)", "44(2)", "44(3)", "44(4)", "44(5)", "44(6)", "44(7)", "45(1)", "45(1.1)", "45(2)", "46(1)", "46(2)", "47(1)", "47(2)", "47(3)", "47(4)", "47(5)", "47(6)", "47(7)", "47(8)", "47(9)", "48(1)", "48(2)", "48(3)", "49(1)", "49(2)", "49(3)", "49(4)", "49(5)", "49(6)", "49(7)", "50(1)", "50(2)", "50(3)", "51(1)", "51(2)", "51(3)", "51(4)", "51(5)", "51(6)", "51(7)", "51(8)", "51(9)", "52(1)", "52(2)", "52(3)", "53(1)", "53(2)", "53(3)", "53(4)", "53(5)", "53(6)", "53(7)", "54(1)", "54(1.1)", "54(2)", "55(1)", "55(2)", "56(1)", "56(2)", "56(3)", "56(4)", "56(5)", "56(6)", "56(7)", "56(8)", "56(9)", "57(1)", "57(2)", "57(3)", "58(1)", "58(2)", "58(3)", "58(4)", "58(5)", "58(6)", "58(7)", "59(1)", "59(2)", "59(3)", "60(1)", "60(2)", "60(3)", "60(4)", "60(5)", "60(6)", "60(7)", "60(8)", "60(9)", "61(1)", "61(2)", "61(3)", "62(1)", "62(2)", "62(3)", "62(4)", "62(5)", "62(6)", "62(7)", "63(1)", "63(1.1)", "63(2)", "64(1)", "64(2)", "65(1)", "65(2)", "65(3)", "65(4)", "65(5)", "65(6)", "65(7)", "65(8)", "65(9)", "66(1)", "66(2)", "66(3)", "67(1)", "67(2)", "67(3)", "67(4)", "67(5)", "67(6)", "67(7)", "68(1)", "68(2)", "68(3)", "69(1)", "69(2)", "69(3)", "69(4)", "69(5)", "69(6)", "69(7)", "69(8)", "69(9)", "70(1)", "70(2)", "70(3)", "71(1)", "71(2)", "71(3)", "71(4)", "71(5)", "71(6)", "71(7)", "72(1)", "72(2)", "72(3)", "73(1)", "73(2)", "73(3)", "73(4)", "73(5)", "73(6)", "73(7)", "73(8)", "74(1)", "74(2)", "75(1)", "75(2)", "76(1)", "76(2)", "76(3)", "76(4)", "76(5)", "77(1)", "77(2)", "77(3)", "79(1)", "79(2)", "80(1)", "80(2)", "81(1)", "81(2)", "81(3)", "82(1)", "82(2)", "82(3)", "82(4)", "82(5)", "82(6)", "82(7)", "83(1)", "83(2)", "83(3)", "84(1)", "84(2)", "84(3)", "84(4)", "84(5)", "84(6)", "85(1)", "85(2)", "91(1)", "91(2)", "94(1)", "94(2)", "94(3)", "94(4)", "94(5)", "96(1)", "96(2)", "100(1)", "100(2)", "101(1)", "101(2)", "102(1)", "102(2)", "102(3)", "102(4)", "102(5)", "102(6)", "103(1)", "103(1.1)", "103(2)", "103(3)", "103(4)", "104(1)", "104(1.1)", "104(2)", "105(1)", "105(2)", "106(1)", "106(1.1)", "106(2)", "106(3)", "106(4)", "111(1)", "111(2)", "111(3)", "111(4)", "112(1)", "112(2)", "114(1)", "114(2)", "116(1)", "116(2)", "117(1)", "117(1.1)", "117(2)", "117(3)", "117(4)", "118(1)", "118(2)", "118(3)", "119(1)", "119(2)", "121(1)", "121(2)", "121(3)", "122(1)", "122(2)", "122(3)", "122(4)", "128(1)", "128(2)", "128(3)", "129(1)", "129(2)", "131(1)", "131(2)", "132(1)", "132(2)", "138(1)", "138(2)", "138(3)", "138(4)", "139(1)", "139(2)", "140(1)", "140(2)", "140(3)", "140(4)", "140(5)", "140(6)", "140(7)", "140(8)", "140(9)", "140(10)", "140(11)", "141(1)", "141(2)", "141(3)", "141(4)", "142(1)", "142(2)", "142(3)", "142(4)", "142(5)", "142(6)", "143(1)", "143(2)", "143(3)", "144(1)", "144(2)", "145(1)", "145(2)", "145(3)"]
def currentFrenchSubsections : List String := ["5.1(1)", "5.1(2)", "7(1)", "7(2)", "7(3)", "11(1)", "11(2)", "17(1)", "17(2)", "17(3)", "21(1)", "21(2)", "23(1)", "23(2)", "23(3)", "23(4)", "27(1)", "27(2)", "29(1)", "29(2)", "29(3)", "30(1)", "30(2)", "30(3)", "30(4)", "31(1)", "31(2)", "31(3)", "32(1)", "32(2)", "36(1)", "36(2)", "38(1)", "38(2)", "39(1)", "39(2)", "39(3)", "40(1)", "40(2)", "40(3)", "40(4)", "40(5)", "42(1)", "42(2)", "42(3)", "42(4)", "42(5)", "42(6)", "42(7)", "42(8)", "42(9)", "43(1)", "43(2)", "43(3)", "44(1)", "44(2)", "44(3)", "44(4)", "44(5)", "44(6)", "44(7)", "45(1)", "45(1.1)", "45(2)", "46(1)", "46(2)", "47(1)", "47(2)", "47(3)", "47(4)", "47(5)", "47(6)", "47(7)", "47(8)", "47(9)", "48(1)", "48(2)", "48(3)", "49(1)", "49(2)", "49(3)", "49(4)", "49(5)", "49(6)", "49(7)", "50(1)", "50(2)", "50(3)", "51(1)", "51(2)", "51(3)", "51(4)", "51(5)", "51(6)", "51(7)", "51(8)", "51(9)", "52(1)", "52(2)", "52(3)", "53(1)", "53(2)", "53(3)", "53(4)", "53(5)", "53(6)", "53(7)", "54(1)", "54(1.1)", "54(2)", "55(1)", "55(2)", "56(1)", "56(2)", "56(3)", "56(4)", "56(5)", "56(6)", "56(7)", "56(8)", "56(9)", "57(1)", "57(2)", "57(3)", "58(1)", "58(2)", "58(3)", "58(4)", "58(5)", "58(6)", "58(7)", "59(1)", "59(2)", "59(3)", "60(1)", "60(2)", "60(3)", "60(4)", "60(5)", "60(6)", "60(7)", "60(8)", "60(9)", "61(1)", "61(2)", "61(3)", "62(1)", "62(2)", "62(3)", "62(4)", "62(5)", "62(6)", "62(7)", "63(1)", "63(1.1)", "63(2)", "64(1)", "64(2)", "65(1)", "65(2)", "65(3)", "65(4)", "65(5)", "65(6)", "65(7)", "65(8)", "65(9)", "66(1)", "66(2)", "66(3)", "67(1)", "67(2)", "67(3)", "67(4)", "67(5)", "67(6)", "67(7)", "68(1)", "68(2)", "68(3)", "69(1)", "69(2)", "69(3)", "69(4)", "69(5)", "69(6)", "69(7)", "69(8)", "69(9)", "70(1)", "70(2)", "70(3)", "71(1)", "71(2)", "71(3)", "71(4)", "71(5)", "71(6)", "71(7)", "72(1)", "72(2)", "72(3)", "73(1)", "73(2)", "73(3)", "73(4)", "73(5)", "73(6)", "73(7)", "73(8)", "74(1)", "74(2)", "75(1)", "75(2)", "76(1)", "76(2)", "76(3)", "76(4)", "76(5)", "77(1)", "77(2)", "77(3)", "79(1)", "79(2)", "80(1)", "80(2)", "81(1)", "81(2)", "81(3)", "82(1)", "82(2)", "82(3)", "82(4)", "82(5)", "82(6)", "82(7)", "83(1)", "83(2)", "83(3)", "84(1)", "84(2)", "84(3)", "84(4)", "84(5)", "84(6)", "85(1)", "85(2)", "91(1)", "91(2)", "94(1)", "94(2)", "94(3)", "94(4)", "94(5)", "96(1)", "96(2)", "100(1)", "100(2)", "101(1)", "101(2)", "102(1)", "102(2)", "102(3)", "102(4)", "102(5)", "102(6)", "103(1)", "103(1.1)", "103(2)", "103(3)", "103(4)", "104(1)", "104(1.1)", "104(2)", "105(1)", "105(2)", "106(1)", "106(1.1)", "106(2)", "106(3)", "106(4)", "111(1)", "111(2)", "111(3)", "111(4)", "112(1)", "112(2)", "114(1)", "114(2)", "116(1)", "116(2)", "117(1)", "117(1.1)", "117(2)", "117(3)", "117(4)", "118(1)", "118(2)", "118(3)", "119(1)", "119(2)", "121(1)", "121(2)", "121(3)", "122(1)", "122(2)", "122(3)", "122(4)", "128(1)", "128(2)", "128(3)", "129(1)", "129(2)", "131(1)", "131(2)", "132(1)", "132(2)", "138(1)", "138(2)", "138(3)", "138(4)", "139(1)", "139(2)", "140(1)", "140(2)", "140(3)", "140(4)", "140(5)", "140(6)", "140(7)", "140(8)", "140(9)", "140(10)", "140(11)", "141(1)", "141(2)", "141(3)", "141(4)", "142(1)", "142(2)", "142(3)", "142(4)", "142(5)", "142(6)", "143(1)", "143(2)", "143(3)", "144(1)", "144(2)", "145(1)", "145(2)", "145(3)"]

def englishBefore : String := "51(1)"
def englishAfter : String := "5(1)"
def french : String := "51(1)"
def hypotheticalRepair : String := "51(1)"

inductive Subject where
  | generalPurpose
  | telecomInitialPlan
  deriving DecidableEq, BEq

/-- A deliberately partial, manually classified table for two reviewed sections. -/
def reviewedSubject : Nat → Option Subject
  | 5 => some .generalPurpose
  | 51 => some .telecomInitialPlan
  | _ => none

def englishAfterSection : Nat := 5
def frenchSection : Nat := 51

theorem first_reading_reference_resolves : reviewedDraftSubsections.contains englishBefore = true := by decide

theorem committee_reference_is_missing_in_reviewed_draft : reviewedDraftSubsections.contains englishAfter = false := by decide

theorem current_english_reference_is_missing : currentEnglishSubsections.contains englishAfter = false := by decide

theorem current_french_reference_resolves : currentFrenchSubsections.contains french = true := by decide

theorem current_literal_targets_differ : englishAfter ≠ french := by decide

theorem original_and_french_targets_agree : englishBefore = french := by decide

theorem hypothetical_repair_restores_current_target : currentEnglishSubsections.contains hypotheticalRepair = true := by decide

theorem hypothetical_repair_matches_french : hypotheticalRepair = french := by decide

theorem english_target_section_has_different_subject : reviewedSubject englishAfterSection ≠ some Subject.telecomInitialPlan := by decide

theorem french_target_section_has_plan_subject : reviewedSubject frenchSection = some Subject.telecomInitialPlan := by decide

#print axioms first_reading_reference_resolves
#print axioms committee_reference_is_missing_in_reviewed_draft
#print axioms current_english_reference_is_missing
#print axioms current_french_reference_resolves
#print axioms current_literal_targets_differ
#print axioms original_and_french_targets_agree
#print axioms hypothetical_repair_restores_current_target
#print axioms hypothetical_repair_matches_french
#print axioms english_target_section_has_different_subject
#print axioms french_target_section_has_plan_subject

end CanadaLaw.SemanticReview.AccessibleReference
