import pydot
from IPython.display import Image, display
import queue
import numpy as np

class Node ():
  def __init__(self, state,value,operators,parent=None, operator=None,objective=None):
    self.state= state #El tablero competo 
    self.value = value  #Identificador del nodo, por ejemplo "root-0-1" para el nodo raíz, su primer hijo y el segundo hijo de ese hijo
    self.children = []  #Lista de nodos hijos
    self.parent=parent  #Nodo padre, None para el nodo raíz
    self.operator=operator  #Operador que se aplicó para llegar a este nodo, None para el nodo raíz
    self.objective=objective  #Nodo objetivo, None para el nodo raíz, se puede usar para comparar si el nodo es objetivo o no
    self.level=0  #Nivel del nodo en el árbol, 0 para el nodo raíz, se puede usar para calcular el costo del nodo
    self.operators=operators  #Lista de operadores disponibles, por ejemplo [0,1,2,3,4,5,6] para las columnas del tablero de Connect 4
    self.v=0  #Valor de evaluación del nodo, se puede usar para algoritmos como minimax o A*


  def add_child(self, value, state, operator):  #Crear y conectar un hijo
    node=type(self)(value=value, state=state, operator=operator,parent=self,operators=self.operators) #creamos un nuevo nodo con el mismo tipo que el nodo raíz para que sea del nodo que hereda y no del node padre
    node.level=node.parent.level+1  #el nivel del nodo hijo es el nivel del nodo padre + 1
    self.children.append(node)  #|adicionamos el nodo a la lista de hijos del nodo padre
    return node

  def add_node_child(self, node): #conectar un hijo a partir de un nodo ya creado (Lo hacemo en el anterior)
    node.level=node.parent.level+1
    self.children.append(node)
    return node

  #Devuelve todos los estados según los operadores aplicados
  def getchildrens(self):
    return [
        self.getState(i)  #Genera el tablero resultante en cada columna 
          if not self.repeatStatePath(self.getState(i)) #Si no esta lo agrega en el camino 
            else None for i, op in enumerate(self.operators)]

  def getState(self, index):  #Que tablero de resulta de jugar en la columna i 
    pass

  def __eq__(self, other):
    return self.state == other.state

  def __lt__(self, other):
    return self.f() < other.f()


  def repeatStatePath(self, state): #Ya visite este estado 
      return False

  def pathObjective(self):  #Retorna el camino, cuando encutnra un nodo objetivo sube por el arbol hasta llegar a la raiz 
      n=self
      result=[]
      while n is not None:
          result.append(n)
          n=n.parent
      return result

  def heuristic(self):
    return 0

  def cost(self):
    return 1

  def f(self):
    return self.cost()+self.heuristic()

  ### Crear método para criterio objetivo
  ### Por defecto vamos a poner que sea igual al estado objetivo, para cada caso se puede sobreescribir la función
  def isObjective(self):
    return (self.state==self.objective.state) #Convierte el tablaero en algo mas legible para la lectura 

def board_to_label(state):
    """Convert board 2D list to a compact string for node labels."""
    rows = []
    for row in state:
        rows.append(''.join(cell if cell != ' ' else '·' for cell in row))
    return '\n'.join(rows)

#-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Tree ():
  def __init__(self, root ,operators):
    self.root=root
    self.operators=operators

  def printPath(self,n):
    stack=n.pathObjective()
    path=stack.copy()
    while len(stack)!=0:
        node=stack.pop()
        if node.operator is not None:
            print(f'operador:  {self.operators[node.operator]} \t estado: {node.state}')
        else:
            print(f' {node.state}')
    return path

  def reinitRoot(self):
    self.root.operator=None
    self.root.parent=None
    self.root.objective=None
    self.root.children = []
    self.root.level=0

  ## Primero a lo ancho
  def breadthFirst(self,endState):
    self.reinitRoot()
    pq=queue.Queue()
    pq.put(self.root)
    while not pq.empty():
      node=pq.get()
      children=node.getchildrens()
      for i,child in enumerate(children):
        if child is not None:
          newChild=node.add_child(value=node.value+'-'+str(i), state=child, operator=i)
          pq.put(newChild)
          if endState==child:
            return newChild

  ## Primero en profundidad
  def dephFirst(self, endState):
    self.reinitRoot()
    pq=[]
    pq.append(self.root)
    while len(pq)>0:
      node=pq.pop()
      if (node.parent is not None):
        node.parent.add_node_child(node)
      children=node.getchildrens()
      temp=[]
      for i,child in enumerate(children):
        if child is not None:
          newChild=type(self.root)(value=node.value+'-'+str(i),state=child,operator=i,parent=node, operators=node.operators)
          temp.append(newChild)
          if endState==child:
            node.add_node_child(newChild)
            return newChild
      #Adicionar los hijos en forma inversa para que salga primero el primero que se adicionó
      temp.reverse()
      for e in temp:
        pq.append(e)

  ## Costo uniforme
  def costUniform(self,endState):
    self.reinitRoot()
    pq=queue.PriorityQueue()
    pq.put((self.root.cost(),self.root))
    while not pq.empty():
      node=pq.get()[1]
      children=node.getchildrens()
      for i,child in enumerate(children):
        if child is not None:
          newChild=node.add_child(value=node.value+'-'+str(i),
                                  state=child, operator=i)
          pq.put((newChild.cost(),newChild))
          if endState==child:
            return newChild

  ## Primero el mejor
  def bestFirst(self,endState):
    self.reinitRoot()
    pq=queue.PriorityQueue()
    pq.put((self.root.heuristic(),self.root))
    while not pq.empty():
      node=pq.get()[1]
      children=node.getchildrens()
      for i,child in enumerate(children):
        if child is not None:
          newChild=node.add_child(value=node.value+'-'+str(i),
                                  state=child, operator=i)
          pq.put((newChild.heuristic(),newChild))
          if endState==child:
            return newChild

  ## A*
  def Aasterisk(self,endState):
    self.reinitRoot()
    pq=queue.PriorityQueue()
    pq.put((self.root.f(),self.root))
    while not pq.empty():
      node=pq.get()[1]
      children=node.getchildrens()
      for i,child in enumerate(children):
        if child is not None:
          newChild=node.add_child(value=node.value+'-'+str(i),
                                  state=child, operator=i)
          pq.put((newChild.f(),newChild))
          if endState==child:
            return newChild

    ## Generar los hijos del nodo

  def miniMax(self, depth): #le decimos al metodo a que profundidad queremos que explore, por ejemplo minMax(3), es mirar tres niveles solamente, root, hijos, nietos, bisnietos
    self.root.v=self.miniMaxR(self.root, depth, True)
    ## Comparar los hijos de root
    values=[c.v for c in self.root.children]
    maxvalue=max(values)
    index=values.index(maxvalue)
    return self.root.children[index]

  def miniMaxR(self, node, depth, maxPlayer):
    if depth==0 or node.isObjective():
      node.v=node.heuristic()
      return node.heuristic()
    ## Generar los hijos del nodo
    children=node.getchildrens()

    ## Según el jugador que sea en el árbol
    if maxPlayer:
      value=float('-inf')
      for i,child in enumerate(children):
        if child is not None:
          newChild=type(self.root)(value=node.value+'-'+str(i),state=child,operator=i,parent=node,
                                   operators=node.operators,player=False)
          newChild=node.add_node_child(newChild)
          value=max(value,self.miniMaxR(newChild,depth-1,False))
      #node.v=value
      #return value
    else:
      value=float('inf')
      for i,child in enumerate(children):
        if child is not None:
          newChild=type(self.root)(value=node.value+'-'+str(i),state=child,operator=i,parent=node,
                                   operators=node.operators,player=True)
          newChild=node.add_node_child(newChild)
          value=min(value,self.miniMaxR(newChild,depth-1,True))
    node.v=value
    return value

#Alpha-beta
  def alphaBeta(self, depth): #le decimos al metodo a que profundidad queremos que explore, por ejemplo minMax(3), es mirar tres niveles solamente, root, hijos, nietos, bisnietos
    self.root.children = []
    alpha = float('-inf')
    beta = float('inf')
    start_as_max = self.root.player #Se inicializa como min en este caso y es la A porque es la ia 
    self.root.v=self.alphaBetaRecursive(self.root, depth, start_as_max, alpha, beta)
    ## Comparar los hijos de root
    values=[c.v for c in self.root.children] #comprobamos que el metodo lo hizo bien
    if start_as_max:
      return self.root.children[values.index(max(values))]
    else: 
      return self.root.children[values.index(min(values))]

  def alphaBetaRecursive(self, node, depth, maxPlayer, alpha, beta):
    if depth==0 or node.isObjective():
      node.v=node.heuristic()
      return node.heuristic()
    
    ## Generar los hijos del nodo
    children=node.getchildrens()
    ## Según el jugador que sea en el árbol
    if maxPlayer:
      for i,child in enumerate(children):
        if child is not None:
          newChild=type(self.root)(value=node.value+'-'+str(i),state=child,operator=i,parent=node,
                                   operators=node.operators,player=False)
          newChild=node.add_node_child(newChild)
          TempAlpha = self.alphaBetaRecursive(newChild, depth-1, False, alpha, beta)
          if TempAlpha > alpha:
            alpha = TempAlpha
          if alpha >= beta:
            node.v =alpha
            return alpha
      node.v= alpha
      return alpha
    else:
      for i,child in enumerate(children):
        if child is not None:
          newChild=type(self.root)(value=node.value+'-'+str(i),state=child,operator=i,parent=node,
                                   operators=node.operators,player=True)
          newChild=node.add_node_child(newChild)
          TempBeta = self.alphaBetaRecursive(newChild, depth-1, True, alpha, beta)
          if TempBeta < beta:
            beta = TempBeta
          if alpha >= beta:
            node.v = beta
            return beta
      node.v= beta
      return beta

  ## Método para dibujar el árbol
  def draw(self,path):
    graph = pydot.Dot(graph_type='graph')
    nodeGraph=pydot.Node(str(self.root.state)+"-"+str(0),
                          label=str(self.root.state),shape ="circle",
                          style="filled", fillcolor="red")
    graph.add_node(nodeGraph)
    path.pop()
    return self.drawTreeRec(self.root,nodeGraph,graph,0,path.pop(),path)

  ## Método recursivo para dibujar el árbol
  def drawTreeRec(self,r,rootGraph,graph,i,topPath,path):
    if r is not None:
      children=r.children
      for j,child in enumerate(children):
        i=i+1
        color="white"
        if topPath.value==child.value:
          if len(path)>0:topPath=path.pop()
          color='red'
        c=pydot.Node(child.value,label=str(child.state)+r"\n"+r"\n"+"f="+str(child.heuristic())+r"\n"+str(child.v),
                      shape ="circle", style="filled",
                      fillcolor=color)
        graph.add_node(c)
        graph.add_edge(pydot.Edge(rootGraph, c,
                                  label=str(child.operator)+'('+str(child.cost())+')'))
        graph=self.drawTreeRec(child,c,graph,i,topPath,path)  # recursive call
      return graph
    else:
      return graph

#-------------------------------------------------------------------------------------------------------------------------------------------------------------------------

class NodeConnect4(Node):
    def __init__(self, player=True, **kwargs):
        super(NodeConnect4, self).__init__(**kwargs)
        self.player = player
        if player:
            self.v = float('-inf')
        else:
            self.v = float('inf')

    def getState(self, index):
        # index is the column (0-6) where the piece is dropped
        col = self.operators[index]  # operators = [0, 1, 2, 3, 4, 5, 6]
        state = self.state

        # Find the lowest empty row in that column (gravity)
        row = None
        for r in range(5, -1, -1):  # start from bottom row (row 5) going up
            if state[r][col] == ' ':
                row = r
                break

        # If the column is full, this move is invalid
        if row is None:
            return None

        # Copy state and place piece
        nextState = [f.copy() for f in state]
        nextState[row][col] = 'R' if self.player else 'A'

        return nextState

    def cost(self):
        return self.level

    def isObjective(self):
        # Check all lines of 4 for a winner, or a full board for a draw
        lines = self.lineas()
        for line in lines:
            if line[0] != ' ' and all(x == line[0] for x in line):
                return True
        # Draw: no empty spaces
        if not np.isin([' '], self.state):
            return True
        return False

    def lineas(self):
        lines = []
        rows, cols = 6, 7

        # All horizontal windows of 4
        for r in range(rows):
            for c in range(cols - 3):
                lines.append([self.state[r][c+i] for i in range(4)])

        # All vertical windows of 4
        for r in range(rows - 3):
            for c in range(cols):
                lines.append([self.state[r+i][c] for i in range(4)])

        # Diagonal (down-right)
        for r in range(rows - 3):
            for c in range(cols - 3):
                lines.append([self.state[r+i][c+i] for i in range(4)])

        # Diagonal (down-left / anti-diagonal)
        for r in range(rows - 3):
            for c in range(3, cols):
                lines.append([self.state[r+i][c-i] for i in range(4)])

        return lines

    def heuristic(self):
        # If game is already won/lost, return terminal score
        for line in self.lineas():
            if all(x == 'R' for x in line):
                return 1000 - self.level  # prefer faster wins, slower losses
            if all(x == 'A' for x in line):
                return -1000 + self.level  # prefer faster wins, slower losses

        score = 0
        for line in self.lineas():
            r_count = line.count('R')
            a_count = line.count('A')
            empty_count = line.count(' ')

            # Only lines that are winnable (no opponent pieces blocking)
            if a_count == 0:
                if r_count == 3:
                    score += 100
                elif r_count == 2:
                    score += 10
                elif r_count == 1:
                    score += 1
            if r_count == 0:
                if a_count == 3:
                    score -= 100
                elif a_count == 2:
                    score -= 10
                elif a_count == 1:
                    score -= 1

        centre = [self.state[r][3] for r in range(6)]
        score += centre.count('R') * 3
        score -= centre.count('A') * 3

        return score

#-----------------------------------------------------------------------------------------------------------------------------------------------------------------

def get_ai_move(board, ai_piece='A', depth=2):
    player = (ai_piece == 'R')
    root = NodeConnect4(state=board, value='root',
                        operators=[0,1,2,3,4,5,6], player=player)
    tree = Tree(root=root, operators=[0,1,2,3,4,5,6])
    best = tree.alphaBeta(depth=depth)
    if best is None:  #en el caso extremo de que casi todas las columnas este llenas y por alguna razon el algoritmo le hizo prunning a las pocas disponibles, en ese caso miramos que posicion de la ultima fila esta disponible  
        return next(c for c in range(7) if board[0][c] == ' ')
    return best.operator

def drop_piece(board, col, piece): #metodo para simular la gravedad, simplemente toma la columna de la pieza que queremos lanzar, e itera por cada fila de la columna(desde 5 q es el de mas abajo) a ver cual es el primer epacio vacio que encuentra
    new_board = [row.copy() for row in board]
    for r in range(5, -1, -1):
        if new_board[r][col] == ' ':
            new_board[r][col] = piece
            return new_board
    return None  # column full

def check_winner(board):
    lines = []
    for r in range(6):
        for c in range(4): lines.append([(r, c+i) for i in range(4)])
    for r in range(3):
        for c in range(7): lines.append([(r+i, c) for i in range(4)])
    for r in range(3):
        for c in range(4): lines.append([(r+i, c+i) for i in range(4)])
    for r in range(3):
        for c in range(3,7): lines.append([(r+i, c-i) for i in range(4)])
    for line in lines:
        vals = [board[r][c] for r, c in line]
        if vals[0] != ' ' and all(v == vals[0] for v in vals):
            return vals[0]
    if all(board[r][c] != ' ' for r in range(6) for c in range(7)):
        return 'draw'
    return None