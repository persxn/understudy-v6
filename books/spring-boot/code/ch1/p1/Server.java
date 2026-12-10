import java.net.ServerSocket;
import java.net.Socket;

public class Server {
    public static void main(String[] args) throws Exception {
        ServerSocket door = new ServerSocket(8080);
        System.out.println("Lunchbox is waiting at port 8080...");
        Socket visitor = door.accept();
        System.out.println("Someone connected!");
        visitor.close();
        door.close();
    }
}
