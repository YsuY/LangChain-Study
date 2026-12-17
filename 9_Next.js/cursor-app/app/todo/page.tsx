import TodoList from "@/components/TodoList";

export default function TodoPage() {
  return (
    <div className="flex min-h-full flex-1 items-start justify-center bg-zinc-50 px-4 py-12 font-sans dark:bg-black sm:items-center sm:py-16">
      <main className="w-full max-w-xl rounded-2xl border border-zinc-200 bg-white p-6 shadow-sm dark:border-zinc-800 dark:bg-zinc-950 sm:p-8">
        <header className="mb-8 text-center">
          <h1 className="text-2xl font-semibold tracking-tight text-zinc-900 dark:text-zinc-50 sm:text-3xl">
            Todo
          </h1>
          <p className="mt-2 text-sm text-zinc-500 dark:text-zinc-400">
            할 일을 추가하고, 완료 체크하고, 삭제할 수 있습니다.
          </p>
        </header>
        <TodoList />
      </main>
    </div>
  );
}
