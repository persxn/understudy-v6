public class Unwind {

    static void c() {
        System.out.println("c: before the throw");
        throw new IllegalStateException("c failed");
    }

    static void b() {
        System.out.println("b: before calling c");
        c();
        System.out.println("b: after calling c");
    }

    static void a() {
        System.out.println("a: before calling b");
        try {
            b();
            System.out.println("a: b returned");
        } catch (IllegalStateException e) {
            System.out.println("a: caught " + e.getMessage());
        }
        System.out.println("a: done");
    }

    public static void main(String[] args) {
        a();
    }
}
