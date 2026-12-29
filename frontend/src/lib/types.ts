export type Role = "student" | "tutor" | "admin";

export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  display_name: string;
  role: Role;
  avatar: string | null;
  /** Confirmed through the link emailed at registration; required to pay and enroll. */
  email_verified: boolean;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  color: string;
  course_count?: number;
}

export interface Instructor {
  id: number;
  display_name: string;
  /** The fields below come with a single course's details only. */
  expertise?: string;
  bio?: string;
  course_count?: number;
  /** Distinct students across all of the tutor's courses so far. */
  student_count?: number;
}

export interface Certificate {
  code: string;
  course: number | null;
  student_name: string;
  course_title: string;
  instructor_name: string;
  class_hours: number | null;
  duration_weeks: number | null;
  issued_at: string;
}

/** A file attached to a lesson for students to download during the study session. */
export interface LessonResource {
  id: number;
  title: string;
  file_name: string;
  /** Bytes. */
  file_size: number;
  /** Lower-case, without the dot, e.g. "pdf". */
  extension: string;
  order: number;
}

export interface Lesson {
  id: number;
  module: number;
  title: string;
  content: string;
  /** YouTube link for the lesson video; empty when there is none or the lesson is locked. */
  video_url: string;
  /** The YouTube video id to embed, or null. */
  video_id: string | null;
  /** Further YouTube videos on the same subject; empty when the lesson is locked. */
  more_videos: { id: string; title: string; channel: string }[];
  estimated_minutes: number;
  order: number;
  completed: boolean;
  /** True until the user is enrolled (or owns the course); content is then empty. */
  locked: boolean;
  /** Session files. Always listed; downloading needs the same access as the lesson. */
  resources: LessonResource[];
}

export interface Module {
  id: number;
  course: number;
  title: string;
  order: number;
  lessons: Lesson[];
}

/** Complete = every lesson done and every test passed; topic quizzes are practice. */
export interface CourseProgress {
  lessons_done: number;
  lessons_total: number;
  quizzes_passed: number;
  quizzes_total: number;
  tests_passed: number;
  tests_total: number;
  pass_percent: number;
  complete: boolean;
}

export interface Course {
  id: number;
  title: string;
  slug: string;
  description: string;
  category: Category | null;
  instructor: Instructor;
  thumbnail: string | null;
  level: "beginner" | "intermediate" | "advanced";
  status: "draft" | "published";
  price: string;
  original_price: string | null;
  discount_percent: number;
  /** Total hours of live online classes. */
  class_hours: number | null;
  /** Weeks needed to complete the course. */
  duration_weeks: number | null;
  lesson_count: number;
  student_count: number;
  is_enrolled: boolean;
  created_at: string;
  modules?: Module[];
  /** The current user's certificate code, once they've completed the course (course details only). */
  certificate?: string | null;
  /** The current user's way through the course, once enrolled (course details only). */
  progress?: CourseProgress | null;
  /** The current user's latest pending or successful payment for this course (course details only). */
  payment?: Payment | null;
}

export type PaymentProvider = "flutterwave" | "paypal" | "bank_transfer";
export type PaymentStatus = "pending" | "awaiting_review" | "successful" | "failed";

export interface Payment {
  reference: string;
  course: number | null;
  course_title: string;
  provider: PaymentProvider;
  provider_display: string;
  status: PaymentStatus;
  amount: string;
  currency: string;
  payer_name: string;
  review_note: string;
  paid_at: string | null;
  created_at: string;
}

export interface BankDetails {
  bank_name: string;
  account_name: string;
  account_number: string;
  swift_code: string;
  instructions: string;
}

export interface PaymentOptions {
  currency: string;
  providers: Record<PaymentProvider, boolean>;
  bank: BankDetails | null;
}

/** Checkout response: gateways return redirect_url, bank transfer returns bank details. */
export type Checkout = Payment & { redirect_url?: string; bank?: BankDetails | null };

export type QuizKind = "quiz" | "test";

export interface QuizQuestion {
  id: number;
  type: "mcq" | "tf" | "short";
  prompt: string;
  points: number;
  order: number;
  answers: { id: number; text: string }[];
}

export interface Quiz {
  id: number;
  course: number;
  lesson: number | null;
  title: string;
  kind: QuizKind;
  time_limit_minutes: number | null;
  question_count: number;
  questions: QuizQuestion[];
  /** True until the user is enrolled; questions are then empty. */
  locked: boolean;
}

export interface QuizAttempt {
  id: number;
  quiz: number;
  quiz_title: string;
  quiz_kind: QuizKind;
  submitted_at: string;
  score: number;
  max_score: number;
  percent: number;
  results: Record<string, { given: unknown; correct: boolean; correct_answers: (number | string)[]; explanation: string }>;
  /** Set on submit when this attempt completed the course and earned its certificate. */
  certificate?: string | null;
}

/** A quiz or test on the dashboard, with the student's record on it. */
export interface Assessment {
  id: number;
  title: string;
  kind: QuizKind;
  question_count: number;
  time_limit_minutes: number | null;
  attempts: number;
  best_percent: number | null;
}

/** Card-level course info the public catalog shows to visitors. */
export type PublicCourse = Pick<
  Course,
  "id" | "title" | "category" | "instructor" | "thumbnail" | "level" | "price"
  | "original_price" | "discount_percent" | "class_hours" | "duration_weeks" | "lesson_count" | "student_count"
>;

export interface PublicCatalog {
  total_courses: number;
  total_categories: number;
  results: PublicCourse[];
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface ChatMessage {
  id: number | string;
  role: "user" | "assistant";
  content: string;
  follow_ups: string[];
  created_at: string;
}

export interface Conversation {
  id: number;
  title: string;
  subject: string;
  socratic_mode: boolean;
  updated_at: string;
  messages?: ChatMessage[];
}

export interface Dashboard {
  user: { display_name: string; role: Role };
  stats: {
    enrolled_courses: number;
    completed_lessons: number;
    learning_minutes: number;
    lessons_this_week: number;
    streak_days: number;
    quiz_average: number | null;
    quizzes_taken: number;
  };
  courses: {
    id: number; title: string; completed_lessons: number; total_lessons: number; percent: number;
    certificate: string | null; assessments: Assessment[];
  }[];
  weekly_activity: { date: string; minutes: number }[];
  recent_conversations: { id: number; title: string; updated_at: string }[];
  certificates: Certificate[];
  /** Tutors and admins only. */
  teaching: { courses: number; students: number } | null;
}
