import java.io.PrintStream;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.Scanner;

public class Server {
    public static void main(String[] args) throws Exception {
        ServerSocket door = new ServerSocket(8080);
        System.out.println("Lunchbox is waiting at port 8080...");
        while (true) {
            Socket visitor = door.accept();
            Scanner in = new Scanner(visitor.getInputStream());
            String requestLine = in.nextLine();
            while (in.hasNextLine() && !in.nextLine().isEmpty()) {
                // skip the headers: we only need the first line today
            }
            String[] parts = requestLine.split(" ");
            String method = parts[0];
            String path = parts[1];
            System.out.println(method + " " + path);
            send(visitor, "200 OK", "You asked for " + path + "\n");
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
