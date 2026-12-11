type Availability = 'planned' | 'available'
export interface Product {
  id: string
  name: string
  subject: string
  description: string
  chapters: number
  mark: string
  tone: string
  phase: number
  availability: Availability
  output: 'static' | 'dist'
  routes?: readonly string[]
}
export const products: readonly Product[] = [
  { id: 'formetofy', name: 'Formetofy', subject: 'Higher Mathematics', description: 'Recall formulas, practise with a math keyboard, and revisit the questions you missed.', chapters: 5, mark: '∫', tone: 'blue', phase: 2, availability: 'available', output: 'dist', routes: ['index', 'practice', 'practice/:chapter', 'formulas', 'formulas/:chapter', 'creator', 'progress'] },
  { id: 'bangugenic', name: 'Bangugenic', subject: 'Bangla', description: 'Build your command of Bangla grammar with flashcards, quizzes, and chapter rules.', chapters: 7, mark: 'অ', tone: 'clay', phase: 3, availability: 'available', output: 'static' },
  { id: 'englishify', name: 'Englishify', subject: 'English', description: 'Work through sentence changes, passage exercises, and word pairs for English 2nd Paper.', chapters: 6, mark: 'Aa', tone: 'sage', phase: 4, availability: 'available', output: 'static' },
]

export const entryFor = (product: Product) => `/tools/${product.id}/`
