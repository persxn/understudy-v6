import java.io.PrintStream;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.reflect.Method;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.Scanner;

public class Server {
    public static void main(String[] args) throws Exception {
        Method[] methods = Pages.class.getDeclaredMethods();
        ServerSocket door = new ServerSocket(8080);
        System.out.println("Lunchbox is waiting at port 8080...");
        while (true) {
            Socket visitor = door.accept();
            Scanner in = new Scanner(visitor.getInputStream());
            String requestLine = in.nextLine();
            while (in.hasNextLine() && !in.nextLine().isEmpty()) {
                // skip the headers
            }
            String path = requestLine.split(" ")[1];
            String body = null;
            for (Method m : methods) {
                Route r = m.getAnnotation(Route.class);
                if (r != null && r.value().equals(path)) {
                    System.out.println(path + " -> " + m.getName() + "()");
                    body = (String) m.invoke(null);
                }
            }
            if (body == null) {
                send(visitor, "404 Not Found", "Nothing at " + path + "\n");
            } else {
                send(visitor, "200 OK", body);
            }
            visitor.close();
        }
    }

    static void send(Socket visitor, String status, String body) throws Exception {
        byte[] bytes = body.getBytes("UTF-8");
        PrintStream out = new PrintStream(visitor.getOutputStream(), true, "UTF-8");
        out.print("HTTP/1.1 " + status + "\r\n");
        out.print("Content-Type: text/plain; charset=UTF-8\r\n");
        out.print("Content-Length: " + bytes.length + "\r\n");
        out.print("\r\n");
        out.print(body);
        out.flush();
    }
}

@Retention(RetentionPolicy.RUNTIME)
@interface Route {
    String value();
}

class Pages {
    @Route("/")
    static String home() {
        return "Welcome to Lunchbox! Try /menu\n";
    }

    @Route("/menu")
    static String menu() {
        return "Idli ₹30\nDosa ₹40\nVada ₹25\n";
    }

    @Route("/hours")
    static String hours() {
        return "Open 12:40 to 13:00\n";
    }
}
