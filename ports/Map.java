import net.fabricmc.mappingio.*;
import net.fabricmc.mappingio.tree.*;
import net.fabricmc.mappingio.format.MappingFormat;
import java.nio.file.Path;
class Map {
 public static void main(String[] a)throws Exception{
 var tree=new MemoryMappingTree();
 MappingReader.read(Path.of("moj.txt"),tree);
 try(var w=MappingWriter.create(Path.of("moj.tiny"), MappingFormat.TINY_2_FILE)){tree.accept(w);}
 }
}
